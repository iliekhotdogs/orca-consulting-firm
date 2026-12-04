"""`atlas wave`: start every READY Fishbone job as a fresh native Orca worker, in parallel (RULES R-05..R-07)."""

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from uuid import uuid4

import atlas_bots as bots
import atlas_fishbone as fishbone
from atlas_io import atomic_write_text, file_lock

MAX_WAVE = 4
LEDGER = ".atlas/wave.json"


def plan_wave(project: Path, kit_root: Path, only=None, started=None, retries=None):
    """Return (starts, skipped). Pure planning; no Orca calls."""
    state = fishbone.inspect(project)
    profiles = bots.load_all_bots(kit_root, include_optional=True)
    models = bots.load_models(kit_root)
    jobs = {job["id"]: job for job in state["jobs"]}
    started = started if started is not None else read_ledger(project / LEDGER)
    retries = retries or set()
    starts, skipped = [], []
    for job in state["jobs"]:
        ident = job["id"]
        if only and ident not in only:
            continue
        role = str(job.get("owner", "")).strip().lower()
        if job["status"] not in {"READY", "STALE"}:
            skipped.append((ident, job["status"]))
        elif role == "atlas":
            skipped.append((ident, "owned by Atlas; do it in-session"))
        elif ident in started and ident not in retries:
            skipped.append((ident, f"recorded attempt ({started[ident].get('dispatch') or 'unresolved identity'})"))
        elif not (project / "orders" / f"{ident}.md").is_file():
            skipped.append((ident, f"missing orders/{ident}.md (write it from templates/WORK-ORDER.md)"))
        elif role not in profiles:
            skipped.append((ident, f"unknown role '{role}'"))
        else:
            prof = profiles[role]
            agent = job.get("agent") or prof.get("agent") or "antigravity"
            if role == "gauge" and not job.get("agent") and any(
                jobs[need]["owner"].strip().lower() == "forge"
                and (started.get(need, {}).get("agent") or jobs[need].get("agent")) == "antigravity"
                for need in job["needs"]
            ):
                agent = "codex"
            model = None
            if agent in {"antigravity", "claude"}:
                tier = prof.get("model") or "balanced"
                model = bots.resolve_model(models, tier, agent)
                if agent == "antigravity" and not model:
                    raise ValueError(f"{ident}: model tier '{tier}' is not mapped for agent '{agent}' in models.yaml")
            starts.append({"job": ident, "role": role, "agent": agent, "model": model})
    starts = starts[:MAX_WAVE]
    repo = repo_root(project)
    parallel = sum(s["role"] == "forge" for s in starts) > 1
    for start in starts:
        job = start["job"]
        other_forge = any(
            ident != job and ident in started and row["status"] != "VERIFIED"
            and row["owner"].strip().lower() == "forge"
            for ident, row in jobs.items()
        )
        if start["role"] == "forge" and (parallel or other_forge):
            # The first Git worktree is the registered repo, even in a linked checkout.
            main = git(repo, "worktree", "list", "--porcelain", "-z").split("\0", 1)[0].removeprefix("worktree ")
            try:
                base = git(repo, "symbolic-ref", "--short", "HEAD")
            except subprocess.CalledProcessError:
                base = git(repo, "rev-parse", "HEAD")
            start["worktree"] = ["--worktree", "new-top-level", "--repo", f"path:{main}",
                                 "--base-branch", base, "--name", job.lower()]
        else:
            start["worktree"] = ["--worktree", f"path:{repo}"]
    return starts, skipped


def git(directory, *args):
    return subprocess.run(["git", "-C", str(directory), *args], capture_output=True,
                          text=True, check=True).stdout.rstrip("\n")


def repo_root(project):
    try:
        return Path(git(project, "rev-parse", "--show-toplevel")).resolve()
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError(f"{project} is not inside a git repo; run `git init` in the target repo first") from error


def read_ledger(path):
    entries = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(entries, dict) or any(not isinstance(entry, dict) for entry in entries.values()):
        raise ValueError(f"Invalid wave ledger: {path}")
    return entries


def orca_command(orca, verb, *args):
    return [orca, "orchestration", verb, "--environment", "local", "--json", "--full", *args]


def read_orca(orca, verb, *args):
    result = subprocess.run(orca_command(orca, verb, *args), capture_output=True, text=True)
    receipt = decode_receipt(result.stdout)
    if result.returncode == 0 and receipt.get("ok") is True and isinstance(receipt.get("result"), dict):
        return receipt["result"]
    code = (receipt.get("error") or {}).get("code") or result.stderr.strip() or "missing JSON receipt"
    raise ValueError(f"{verb}: {code}")


def decode_receipt(output):
    try:
        receipt = json.loads(output)
    except ValueError:
        return {}
    return receipt if isinstance(receipt, dict) else {}


def command(orca, project, start, entry=None, item=None):
    cmd = [orca, "orchestration", "worker-start", "--environment", "local", "--json",
           "--agent", start["agent"], *start["worktree"]]
    entry = entry or {}
    previous = entry.get("retry_of")
    if previous:
        cmd += ["--task", entry["task_id"], "--retry-of", previous]
    else:
        cmd += ["--spec-file", str(project / "orders" / f"{start['job']}.md"),
                "--task-title", entry.get("title") or start["job"]]
    if entry:
        cmd += ["--run", entry["run_id"], "--retry-request", entry["request_id"], "--full"]
    if start.get("model"):
        cmd += ["--model", start["model"]]
    if item is not None:
        cmd += ["--item", str(item)]
    return cmd


def start_identity(result):
    return {
        "run_id": result.get("runId") or (result.get("run") or {}).get("id"),
        "task_id": result.get("taskId"),
        "dispatch": result.get("dispatchId"),
    }


def list_workers(orca, run):
    workers, cursors = [], set()
    args = ["--run", run]
    while True:
        page = read_orca(orca, "worker-list", *args)
        if (page.get("scope") or {}).get("run") != run or not isinstance(page.get("workers"), list):
            raise ValueError(f"worker-list did not identify run {run}")
        workers.extend(page["workers"])
        cursor = (page.get("page") or {}).get("nextCursor")
        if not cursor:
            return workers
        if cursor in cursors:
            raise ValueError(f"worker-list repeated a page for {run}")
        cursors.add(cursor)
        args = ["--run", run, "--cursor", cursor]


def recover_dispatch(orca, project, job, entry):
    """Resolve an attempt using bound IDs or the unique native task title."""
    run, task, dispatch = (entry.get(field) for field in ("run_id", "task_id", "dispatch"))
    previous = entry.get("retry_of")
    request = entry.get("request_id")
    title = entry.get("title")
    request_state = "unavailable"
    if not dispatch and request:
        try:
            lookup = read_orca(orca, "request-show", "--request", request)
        except ValueError:
            lookup = {}
        if lookup:
            request_state = lookup.get("state")
            if lookup.get("requestId") != request or lookup.get("method") not in (None, "orchestration.workerStart"):
                raise ValueError(f"request identity mismatch for {request}")
            receipt = lookup.get("receipt") or {}
            identity = start_identity(receipt)
            if (identity["run_id"] and identity["run_id"] != run
                    or task and identity["task_id"] and identity["task_id"] != task):
                raise ValueError(f"request {request} names a different run or task")
            task = task or identity["task_id"]
            dispatch = identity["dispatch"] or (receipt.get("accepted") or {}).get("dispatchId")
    if not dispatch and not title and not task:
        raise ValueError("legacy receipt has no dispatch identity; inspect native receipts before proceeding")

    # A v1 ledger only knew the dispatch ID. Recover its exact run/task and verify the original spec.
    observation = None
    if dispatch:
        observation = read_orca(orca, "worker-show", "--dispatch", dispatch)
        native = observation.get("dispatch") or {}
        if (native.get("id") != dispatch or not native.get("runId") or not native.get("taskId")
                or run and run != native["runId"] or task and task != native["taskId"]):
            raise ValueError(f"dispatch {dispatch} does not match the recorded run/task")
        run, task = native["runId"], native["taskId"]
    listing = read_orca(orca, "task-list", "--run", run)
    if listing.get("runId") != run or not isinstance(listing.get("tasks"), list):
        raise ValueError(f"task-list did not identify run {run}")
    if title:
        candidates = [row for row in listing["tasks"] if row.get("task_title") == title]
    else:
        candidates = [row for row in listing["tasks"] if row.get("id") == task
                      and row.get("task_title") == job]
        if not entry.get("task_id"):
            spec = (project / "orders" / f"{job}.md").read_text(encoding="utf-8").strip()
            candidates = [row for row in candidates if (row.get("spec") or "").strip() == spec]
    if len(candidates) > 1:
        raise ValueError(f"ambiguous task lookup in {run} for {title or job}")
    if not candidates:
        raise ValueError(f"no exact task in {run} for {title or job} (request {request_state})")
    row = candidates[0]
    latest = row.get("dispatch_id")
    if not latest:
        # Orca clears the task's current dispatch pointer when it settles. Inspect retained attempts.
        retired = set(entry.get("previous_dispatches", []))
        matches = {worker["dispatchId"] for worker in list_workers(orca, run)
                   if worker.get("taskId") == row.get("id") and worker.get("runId") == run
                   and worker.get("dispatchId") and worker["dispatchId"] not in retired}
        if len(matches) > 1:
            raise ValueError(f"ambiguous dispatch lookup for task {row.get('id')} in {run}")
        latest = next(iter(matches), None)
    if (row.get("run_id") != run or not row.get("id") or task and row["id"] != task
            or dispatch and latest != dispatch):
        raise ValueError(f"stale or conflicting native identity in {run} (recorded {dispatch}, current {latest})")
    if not latest or latest == previous:
        raise ValueError(f"new dispatch is unresolved in {run} (request {request_state})")
    if observation is None:
        observation = read_orca(orca, "worker-show", "--dispatch", latest)
    native = observation.get("dispatch") or {}
    if (native.get("id"), native.get("runId"), native.get("taskId")) != (latest, run, row["id"]):
        raise ValueError(f"dispatch {latest} does not match the exact task in {run}")
    projection = observation.get("projection") or {}
    return {"run_id": run, "task_id": row["id"], "dispatch": latest,
            "dispatch_status": native.get("status"), "outcome": projection.get("outcome"),
            "liveness": (projection.get("liveness") or {}).get("verdict")}


def launch(cmd):
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True)
    except OSError as error:
        return 1, {}, "", str(error)
    return proc.returncode, decode_receipt(proc.stdout), proc.stdout.strip(), proc.stderr.strip()


def run_wave(project, kit_root, orca, only=None, retry=False, dry_run=False, item=None):
    path = project / LEDGER
    if dry_run:
        starts, skipped = plan_wave(project, kit_root, only)
        return {"starts": starts, "commands": [command(orca, project, start, item=item) for start in starts],
                "results": [], "skipped": skipped, "blockers": [], "observed": [], "dry_run": True}
    # Serialize the plan/claim/launch transaction across coordinators in this project checkout.
    with file_lock(path):
        entries = read_ledger(path)

        def save():
            atomic_write_text(path, json.dumps(entries, indent=2) + "\n")

        result = {"starts": [], "commands": [], "results": [], "skipped": [], "blockers": [],
                  "observed": [], "dry_run": False, "run": None}
        rows = fishbone.inspect(project)["jobs"]
        retries = set()
        for row in rows:
            job = row["id"]
            if row["status"] not in {"READY", "STALE"} or job not in entries or only and job not in only:
                continue
            entry = entries[job]
            attempt = entry
            if entry.get("state") == "not_started":
                if not retry:
                    result["blockers"].append((job, "Orca reported no effects; correct the failure and use --retry"))
                    continue
                if not entry.get("retry_of"):
                    retries.add(job)
                    continue
                # A rejected retry left its predecessor in place; verify it again before retrying.
                attempt = dict(entry, dispatch=entry["retry_of"], retry_of=None,
                               previous_dispatches=entry["previous_dispatches"][:-1])
            try:
                native = recover_dispatch(orca, project, job, attempt)
            except (OSError, ValueError) as error:
                message = f"{entry.get('dispatch') or entry.get('request_id') or 'legacy receipt'}: {error}"
                entry["blocker"] = message
                result["blockers"].append((job, message))
                save()
                continue
            entry.update(native)
            entry.pop("blocker", None)
            result["observed"].append({"job": job, **native})
            safe_retry = (native["dispatch_status"] in {"failed", "stopped"}
                          and native["liveness"] == "exited")
            active = native["outcome"] == "in_progress" and native["liveness"] == "live"
            completed = native["dispatch_status"] == "completed" and native["outcome"] == "succeeded"
            if retry and safe_retry:
                if attempt is not entry:
                    entry.update(previous_dispatches=attempt["previous_dispatches"])
                retries.add(job)
            elif not (active or completed):
                entry["blocker"] = f"dispatch {native['dispatch']} requires settlement review"
                result["blockers"].append((job, entry["blocker"]))
            save()

        starts, skipped = plan_wave(project, kit_root, only, entries, retries)
        result["skipped"] = skipped
        runs = {entry["run_id"] for entry in entries.values() if entry.get("run_id")}
        if len(runs) > 1:
            result["blockers"].append(("wave", f"conflicting recorded runs: {', '.join(sorted(runs))}"))
            return result
        recorded_run = next(iter(runs), None)
        result["run"] = recorded_run
        if not starts and not recorded_run:
            return result
        bound = (read_orca(orca, "run-current").get("run") or {}).get("id")
        if recorded_run and recorded_run != bound:
            result["blockers"].append(("wave", f"bind the recorded run with `orca orchestration run-use --id {recorded_run}`"))
            return result
        if not starts:
            return result
        if any("new-top-level" in start["worktree"] for start in starts):
            # New worktrees see committed project files from the selected base.
            if git(project, "status", "--porcelain", "--", ".", ":(exclude).atlas"):
                raise ValueError(f"Commit the project folder first so worker worktrees can see it: {project}")
        if not bound:
            created = read_orca(orca, "run-create", "--objective", f"Atlas wave: {project.name}")
            bound = (created.get("run") or {}).get("id")
            if not bound:
                raise ValueError("Orca did not return the Run identity; inspect run-current before proceeding")
        result.update(starts=starts, run=bound)
        for start in starts:
            job = start["job"]
            old = entries.get(job) or {}
            request = str(uuid4())
            # The run-scoped title survives caller changes even when the request receipt is absent.
            entry = {"run_id": bound, "request_id": request, "agent": start["agent"],
                     "state": "intent", "title": f"{job} [atlas:{request}]"}
            if item is not None:
                entry["item"] = item
            if old.get("dispatch"):
                entry.update(task_id=old["task_id"], retry_of=old["dispatch"], title=old.get("title"),
                             previous_dispatches=[*old.get("previous_dispatches", []), old["dispatch"]])
            entries[job] = entry
            result["commands"].append(command(orca, project, start, entry, item))
        save()
        with ThreadPoolExecutor(max_workers=len(starts)) as pool:
            futures = {pool.submit(launch, cmd): start for cmd, start in zip(result["commands"], starts)}
            for future in as_completed(futures):
                start = futures[future]
                job = start["job"]
                entry = entries[job]
                code, receipt, output, error = future.result()
                response = receipt.get("result") or {}
                identity = start_identity(response)
                entry["exit"] = code
                state = response.get("state")
                if (receipt.get("ok") is True and all(identity.values()) and identity["run_id"] == bound
                        and (not entry.get("task_id") or entry["task_id"] == identity["task_id"])
                        and entry.get("retry_of") != identity["dispatch"]):
                    entry.update(identity, state=state)
                elif (not any(identity.values())
                      and ((receipt.get("error") or {}).get("data") or {}).get("effectsApplied") is False):
                    entry["state"] = "not_started"
                if response.get("linkedItem"):
                    entry["linked_item"] = response["linkedItem"]
                pending = state == "starting" or (state == "outcome_unknown" and
                          (response.get("turnStart") == "unobserved" or response.get("stage") == "turn_start_unobserved"))
                if not entry.get("dispatch") or state != "ready" and not pending:
                    entry["blocker"] = (f"inspect {entry.get('dispatch') or entry['request_id']} for launch settlement")
                    result["blockers"].append((job, entry["blocker"]))
                save()
                result["results"].append({**start, **entry, "dispatch": entry.get("dispatch"),
                                           "receipt": output, "stderr": error})
        order = {start["job"]: i for i, start in enumerate(starts)}
        result["results"].sort(key=lambda row: order[row["job"]])
        return result
