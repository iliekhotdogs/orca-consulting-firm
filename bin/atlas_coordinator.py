"""Advance an explicitly bound Fishbone plan from native Orca results."""

import hashlib
import json
import re
import time
from pathlib import Path
from uuid import uuid4

import atlas_bots as bots
import atlas_fishbone as fishbone
from atlas_io import atomic_write_text, file_lock


GATES = {"local_checks", "independent_approval", "live_acceptance", "owner_authorization"}
SETTLED_FAILURES = {"failed", "stopped", "canceled", "cancelled", "abandoned", "errored"}


def digest(path):
    try:
        return fishbone.read_digest(path)
    except FileNotFoundError:
        return None


def artifact_digests(project, job_id):
    paths = (fishbone.handoff_path(job_id), fishbone.evidence_path(job_id))
    return [digest(fishbone.local_path(project, path)) for path in paths]


class Coordinator:
    def __init__(self, project, kit_root, runtime, verify_handoff):
        self.project = project
        self.runtime = runtime
        self.verify_handoff = verify_handoff
        self.state_path = fishbone.local_path(project, ".atlas/coordinator.json")
        if project.parent.name != "projects":
            raise ValueError("Use an Atlas project at <registered-workspace>/projects/<project>")
        raw = self.read_object(fishbone.local_path(project, "COORDINATOR.json"))
        self.run_id, self.candidate, self.tasks = (raw.get(key) for key in ("run_id", "candidate", "tasks"))
        if not self.valid_id(self.run_id) or not self.valid_candidate(self.candidate):
            raise ValueError("COORDINATOR.json needs a run ID and a full lowercase Git candidate SHA")
        lint = fishbone.lint_plan(project, kit_root=kit_root)
        if not lint["valid"]:
            raise ValueError("Fishbone lint failed: " + "; ".join(lint["errors"]))
        _, self.jobs, _, self.order = fishbone.load_plan(project)
        if (
            not isinstance(self.tasks, dict)
            or self.tasks.keys() != self.jobs.keys()
            or not all(self.valid_id(task) for task in self.tasks.values())
            or len(set(self.tasks.values())) != len(self.tasks)
        ):
            raise ValueError("Bind every Fishbone job to a distinct exact Orca task ID in COORDINATOR.json")
        for job in self.jobs.values():
            requires = job.get("requires", [])
            if not isinstance(requires, list) or any(not isinstance(gate, str) or gate not in GATES for gate in requires):
                raise ValueError(f"{job['id']} requires must list known evidence gates")
        self.validate_launch_scope(kit_root)
        self.binding = {
            "run_id": self.run_id,
            "candidate": self.candidate,
            "tasks": self.tasks,
            "plan_sha256": self.plan_digest(),
        }

    def validate_launch_scope(self, kit_root):
        profiles = bots.load_all_bots(kit_root, include_optional=True)
        unsupported = []
        for job_id, job in self.jobs.items():
            owner = job["owner"].strip().lower()
            if owner not in profiles:
                raise ValueError(f"{job_id}: unknown bot profile '{owner}'")
            agent = str(profiles[owner].get("agent") or "antigravity")
            if bots.unenforced_launch_scope(agent):
                unsupported.append(f"{job_id}: {owner} ({agent})")
        if unsupported:
            raise ValueError(
                "atlas coordinate requires enforced tool and MCP scope for every job. "
                "Use atlas wave for jobs with unenforced scope.\n" + "\n".join(unsupported)
            )

    @staticmethod
    def valid_id(value):
        return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]+", value) is not None

    @staticmethod
    def valid_candidate(value):
        return isinstance(value, str) and re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", value) is not None

    @staticmethod
    def read_object(path):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Expected a JSON object in {path}")
        return data

    def plan_digest(self):
        plan, _, criteria, _ = fishbone.load_plan(self.project)
        approved = {"plan": plan, "criteria": criteria}
        return hashlib.sha256(json.dumps(approved, sort_keys=True).encode()).hexdigest()

    def load(self):
        config = self.read_object(fishbone.local_path(self.project, "COORDINATOR.json"))
        if any(config.get(key) != self.binding[key] for key in ("run_id", "candidate", "tasks")) or (
            self.plan_digest() != self.binding["plan_sha256"]
        ):
            raise ValueError("The coordinator binding changed while the process was running. Inspect the saved run before resuming.")
        if not self.state_path.exists():
            return {"binding": self.binding, "gates": {}, "attempts": {}, "canceled": False}
        state = self.read_object(self.state_path)
        if state.get("binding") != self.binding:
            raise ValueError("Run, candidate, task binding or Fishbone jobs changed. Restore the approved plan or use a new project.")
        if (
            not isinstance(state.get("canceled"), bool)
            or not isinstance(state.get("gates"), dict)
            or not isinstance(state.get("attempts"), dict)
            or any(
                job not in self.jobs or not isinstance(attempt, dict) or not self.valid_id(attempt.get("id"))
                or not isinstance(attempt.get("before"), list) or len(attempt["before"]) != 2
                for job, attempt in state["attempts"].items()
            )
        ):
            raise ValueError("Coordinator state is invalid. Restore the recorded state before advancing.")
        return state

    def save(self, state):
        atomic_write_text(self.state_path, json.dumps(state, indent=2, sort_keys=True) + "\n")

    def attest(self, kind, candidate, evidence):
        if candidate != self.candidate:
            raise ValueError("Attestation candidate does not match the bound candidate")
        path = fishbone.local_path(self.project, evidence)
        proof = fishbone.read_digest(path)
        with file_lock(self.state_path):
            state = self.load()
            state["gates"][kind] = {
                "candidate": candidate, "path": evidence, "sha256": proof, "source": "operator_attestation",
            }
            self.save(state)
        return self.status()

    def gate_status(self, state, job):
        result = {}
        for kind in job.get("requires", []):
            proof = state["gates"].get(kind)
            if proof is None:
                result[kind] = "missing"
                continue
            try:
                path = fishbone.local_path(self.project, proof["path"])
                valid = proof["candidate"] == self.candidate and digest(path) == proof["sha256"]
            except (KeyError, TypeError, ValueError, OSError):
                valid = False
            result[kind] = "satisfied" if valid else "stale"
        return result

    def describe(self, state):
        board = {job["id"]: job for job in fishbone.inspect(self.project)["jobs"]}
        rows = []
        eligible = {}
        for job_id in self.order:
            job = board[job_id]
            attempt = state["attempts"].get(job_id)
            native = state.get("native_tasks", {}).get(job_id, {})
            gates = self.gate_status(state, job)
            missing = [f"{kind} ({value})" for kind, value in gates.items() if value != "satisfied"]
            pending = [ident for ident in job["needs"] if eligible.get(ident) != "verified"]
            if attempt and attempt.get("verified") and job["status"] == "VERIFIED" and not missing and not pending:
                status, reason = "verified", job["reason"]
            elif state["canceled"]:
                status = "cancel_pending" if attempt and not (attempt.get("verified") or attempt.get("stop_confirmed")) else "canceled"
                reason = "Scheduling stopped. Waiting for exact worker exit." if status == "cancel_pending" else "Run canceled"
                if attempt and attempt.get("error"):
                    reason += f"; {attempt['error']}"
            elif missing:
                status, reason = "waiting", "Waiting for " + ", ".join(missing)
            elif pending or job.get("waiting_on"):
                status, reason = "waiting", job.get("waiting_on") or "Waiting for " + ", ".join(pending)
            elif attempt and (attempt.get("verified") or attempt.get("error")):
                status, reason = "blocked", attempt.get("error") or "Verified Fishbone evidence changed"
            elif attempt:
                status, reason = "active", "Waiting for native task settlement and Fishbone evidence"
            elif job["status"] == "VERIFIED":
                status, reason = "blocked", "Pre-existing Fishbone receipt has no matching coordinator attempt"
            elif native.get("has_attempt"):
                status, reason = "blocked", "Orca already has an attempt for this task outside the coordinator"
            elif native and native["state"] != "ready":
                status, reason = "waiting", f"Orca task is {native['state']}. Waiting for Ready."
            else:
                status, reason = "ready", "Prerequisites and required evidence are current"
            eligible[job_id] = status
            rows.append({
                "id": job_id, "task_id": self.tasks[job_id], "bot": job["owner"],
                "workspace": str(self.project.parent.parent), "status": status, "reason": reason,
                "gates": gates, "worker_id": (attempt or {}).get("dispatch_id"),
                "terminal_handle": (attempt or {}).get("terminal_handle"),
                "native_task_state": native.get("state"), "worker_state": (attempt or {}).get("worker_state"),
            })
        complete = all(row["status"] == "verified" for row in rows)
        statuses = {row["status"] for row in rows}
        execution = (
            "cancel_pending" if "cancel_pending" in statuses else "canceled" if state["canceled"] else "complete" if complete else
            "blocked" if state.get("runtime_error") else "running" if "active" in statuses else
            "ready" if "ready" in statuses else "blocked"
        )
        return {
            "run_id": self.run_id, "candidate": self.candidate, "execution": execution,
            "verification": "Fishbone jobs verified" if complete else "Verification incomplete",
            "runtime_error": state.get("runtime_error"), "jobs": rows,
        }

    def status(self):
        with file_lock(self.state_path):
            return self.describe(self.load())

    def snapshot(self):
        tasks, workers = self.runtime.snapshot(self.run_id)
        by_id = {}
        for task in tasks:
            task_id = task.get("taskId")
            if task_id in self.tasks.values() and task.get("runId") == self.run_id:
                if task_id in by_id:
                    raise ValueError(f"Orca returned duplicate task {task_id}")
                by_id[task_id] = task
        missing = set(self.tasks.values()) - by_id.keys()
        if missing:
            raise ValueError("Orca cannot confirm task bindings in this run: " + ", ".join(sorted(missing)))
        return by_id, [worker for worker in workers if worker.get("runId") == self.run_id]

    def owned_worker(self, workers, job_id, attempt):
        task_id = self.tasks[job_id]
        dispatch = attempt.get("dispatch_id")
        handle = attempt.get("terminal_handle")
        matches = [
            worker for worker in workers
            if worker.get("taskId") == task_id and (
                (dispatch and worker.get("dispatchId") == dispatch)
                or (not dispatch and handle and worker.get("terminalHandle") == handle)
            )
        ]
        if len(matches) > 1:
            raise ValueError(f"Orca returned multiple matches for {job_id}'s dispatch")
        return matches[0] if matches else None

    def recover(self, state, tasks, workers):
        for job_id, attempt in state["attempts"].items():
            if attempt.get("verified"):
                continue
            worker = self.owned_worker(workers, job_id, attempt)
            if not worker:
                attempt.setdefault("error", "Dispatch outcome unknown. Verify the recorded terminal or dispatch in Orca before taking action.")
                continue
            attempt["dispatch_id"] = worker["dispatchId"]
            attempt["worker_state"] = worker["state"]
            attempt.pop("error", None)
            task_id = self.tasks[job_id]
            if any(other.get("taskId") == task_id and other["dispatchId"] != worker["dispatchId"] for other in workers):
                attempt["error"] = "Another dispatch also belongs to the task. Its result cannot be attributed safely."
                continue
            task = tasks[task_id]
            if task["state"] in SETTLED_FAILURES or worker["state"] in SETTLED_FAILURES:
                attempt["error"] = "Native attempt failed or was stopped. Inspect the exact Orca dispatch."
                continue
            if task["state"] != "completed" or not worker.get("successful") or task.get("result") is None:
                if task["state"] == "completed":
                    attempt["error"] = "Task completed without durable success for the owned worker."
                continue
            if worker.get("liveness") != "exited":
                # Avoid starting a second job while the prior worker can still write.
                continue
            try:
                current = artifact_digests(self.project, job_id)
                if any(not now or now == before for now, before in zip(current, attempt["before"])):
                    raise ValueError("The attempt must publish fresh handoff and check evidence")
                inputs = current + [
                    digest(fishbone.local_path(self.project, output))
                    for output in self.jobs[job_id]["outputs"]
                ]
                if None in inputs:
                    raise ValueError("One or more declared outputs are missing")
                if attempt.get("verification_inputs", inputs) != inputs:
                    raise ValueError("Handoff, output or evidence changed after verification intent was saved")
                attempt["verification_inputs"] = inputs
                self.save(state)
                fishbone.record_verification(self.project, job_id, self.verify_handoff)
                self.runtime.record_exit(self.project, attempt["terminal_handle"])
            except (OSError, ValueError) as error:
                attempt["error"] = f"Verification incomplete: {error}"
                continue
            attempt["verified"] = True

    def tick(self):
        with file_lock(self.state_path):
            state = self.load()
            if state["canceled"]:
                self.reconcile_cancellation(state, request_stop=False)
                return self.describe(state)
            try:
                self.runtime.check_candidate(self.project, self.candidate)
                tasks, workers = self.snapshot()
                state.pop("runtime_error", None)
                task_ids_with_workers = {worker.get("taskId") for worker in workers}
                state["native_tasks"] = {
                    job: {"state": tasks[task]["state"], "has_attempt": task in task_ids_with_workers}
                    for job, task in self.tasks.items()
                }
                self.recover(state, tasks, workers)
            except (OSError, RuntimeError, ValueError) as error:
                state["runtime_error"] = str(error)
                self.save(state)
                return self.describe(state)
            self.save(state)
            view = self.describe(state)
            # The initial coordinator supports one live attempt per run.
            if any(not attempt.get("verified") for attempt in state["attempts"].values()):
                return view
            for row in view["jobs"]:
                if row["status"] != "ready":
                    continue
                job_id, task_id = row["id"], row["task_id"]
                attempt = {"id": uuid4().hex, "before": artifact_digests(self.project, job_id)}
                state["attempts"][job_id] = attempt
                self.save(state)

                def prepare(terminal_handle):
                    attempt["terminal_handle"] = terminal_handle
                    self.save(state)

                try:
                    self.runtime.dispatch(
                        self.project, self.run_id, task_id, dict(self.jobs[job_id], candidate=self.candidate),
                        attempt["id"], prepare,
                    )
                except (OSError, RuntimeError, ValueError) as error:
                    attempt["error"] = f"Dispatch needs reconciliation: {error}"
                    self.save(state)
                return self.describe(state)
            return self.describe(state)

    def cancel(self):
        with file_lock(self.state_path):
            state = self.load()
            state["canceled"] = True
            self.save(state)
            self.reconcile_cancellation(state, request_stop=True)
            return self.describe(state)

    def reconcile_cancellation(self, state, *, request_stop):
        pending = {
            job_id: attempt for job_id, attempt in state["attempts"].items()
            if not (attempt.get("verified") or attempt.get("stop_confirmed"))
        }
        if not pending:
            return
        try:
            _, workers = self.snapshot()
            state.pop("runtime_error", None)
            for job_id, attempt in pending.items():
                worker = self.owned_worker(workers, job_id, attempt)
                if not worker:
                    attempt["error"] = "No exact worker match. Inspect Orca before stopping anything."
                    continue
                attempt["dispatch_id"] = worker["dispatchId"]
                attempt["worker_state"] = worker["state"]
                if worker.get("liveness") == "exited":
                    attempt["stop_confirmed"] = True
                    attempt.pop("error", None)
                elif request_stop and not attempt.get("stop_requested"):
                    attempt["stop_requested"] = True
                    attempt["error"] = "Stop outcome unknown until confirmed by Orca"
                    self.save(state)
                    try:
                        self.runtime.stop(attempt["dispatch_id"])
                        attempt["error"] = "Stop requested for exact owned dispatch"
                    except (OSError, RuntimeError, ValueError) as error:
                        attempt["error"] = f"Stop outcome needs inspection: {error}"
        except (OSError, RuntimeError, ValueError) as error:
            state["runtime_error"] = str(error)
        self.save(state)


def run(args, runtime, kit_root, verify_handoff, emit):
    coordinator = Coordinator(Path(args.project_dir).resolve(), kit_root, runtime, verify_handoff)
    command = args.coordinate_command
    if command == "attest":
        emit(coordinator.attest(args.kind, args.candidate, args.evidence))
    elif command == "watch":
        if not 1 <= args.interval <= 60:
            raise ValueError("Watch interval must be from 1 to 60 seconds")
        previous = None
        try:
            while True:
                view = coordinator.tick()
                if view != previous:
                    emit(view)
                    previous = view
                if view["execution"] in {"complete", "canceled"}:
                    break
                time.sleep(args.interval)
        except KeyboardInterrupt:
            return 130
    else:
        emit(getattr(coordinator, command)())
    return 0
