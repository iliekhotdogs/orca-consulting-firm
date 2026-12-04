"""Strict local Orca adapter for the unattended coordinator."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from atlas_io import atomic_write_text


class OrcaRuntime:
    def __init__(self, run_cmd, orca, dispatch_command, mark_terminal):
        self.run_cmd = run_cmd
        self.orca = orca
        self.dispatch_command = dispatch_command
        self.mark_terminal = mark_terminal

    def _call(self, *args):
        proc = self.run_cmd([self.orca, "orchestration", *args, "--environment", "local", "--json", "--full"])
        try:
            envelope = json.loads(proc.stdout)
        except (TypeError, ValueError) as exc:
            raise RuntimeError("Orca returned invalid JSON") from exc
        if not isinstance(envelope, dict):
            raise RuntimeError("Orca returned an invalid response envelope")
        if proc.returncode or envelope.get("ok") is not True:
            error = envelope.get("error")
            if isinstance(error, dict):
                error = error.get("code")
            raise RuntimeError(f"Orca {args[0]} failed ({error or proc.returncode})")
        result = envelope.get("result")
        if not isinstance(result, dict):
            raise RuntimeError("Orca returned an invalid result")
        return result

    def snapshot(self, run_id):
        if not run_id:
            raise ValueError("run_id is required")
        result = self._call("task-list", "--run", run_id)
        if not isinstance(result.get("tasks"), list):
            raise RuntimeError("Orca task snapshot is incomplete")
        tasks = []
        for row in result["tasks"]:
            if not isinstance(row, dict) or not row.get("id") or row.get("run_id") != run_id or not isinstance(row.get("status"), str):
                raise RuntimeError("Orca task snapshot contains an invalid row")
            tasks.append({**row, "taskId": row["id"], "runId": row["run_id"], "state": row.get("status")})
        workers, cursor, seen = [], None, set()
        while True:
            args = ["worker-list", "--run", run_id, "--limit", "100"]
            if cursor:
                args += ["--cursor", cursor]
            page = self._call(*args)
            rows, pagination = page.get("workers"), page.get("page")
            if not isinstance(rows, list) or not isinstance(pagination, dict) or not isinstance(pagination.get("hasMore"), bool):
                raise RuntimeError("Orca worker snapshot is incomplete")
            for row in rows:
                if not isinstance(row, dict) or not row.get("dispatchId") or row.get("runId") != run_id:
                    raise RuntimeError("Orca worker snapshot contains an invalid row")
                projection = row.get("projection") or {}
                evidence = projection.get("evidence") or {}
                liveness = projection.get("liveness") or {}
                state = row.get("workerState")
                successful = (
                    state == "succeeded" and row.get("dispatchStatus") == "completed"
                    and projection.get("outcome") == "succeeded" and evidence.get("durable") is True
                )
                workers.append({
                    **row, "state": state, "successful": successful, "liveness": liveness.get("verdict"),
                    "terminalHandle": row.get("agentTerminalHandle") or (row.get("resource") or {}).get("terminalHandle"),
                })
            if not pagination["hasMore"]:
                break
            cursor = pagination.get("nextCursor")
            if not isinstance(cursor, str) or not cursor or cursor in seen:
                raise RuntimeError("Orca worker pagination did not advance")
            seen.add(cursor)
        return tasks, workers

    def check_candidate(self, project, candidate):
        workspace = project.parent.parent
        git = ["git", "-C", str(workspace)]
        root = self.run_cmd([*git, "rev-parse", "--show-toplevel"])
        head = self.run_cmd([*git, "rev-parse", "--verify", "HEAD"])
        if root.returncode or Path(root.stdout.strip()).resolve() != workspace or head.returncode:
            raise ValueError("The target workspace must be a Git checkout at the bound candidate")
        if head.stdout.strip() != candidate:
            raise ValueError("Workspace HEAD differs from the bound candidate")
        changes = self.run_cmd([
            *git, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", ".",
            f":(exclude,literal){project.relative_to(workspace).as_posix()}", ":(exclude,literal).atlas",
        ])
        if changes.returncode or changes.stdout:
            raise ValueError("Workspace must be clean outside the bound project directory and .atlas")

    def dispatch(self, project, run_id, task_id, job, attempt_id, prepare):
        project = Path(project).resolve()
        if not all((run_id, task_id, job.get("id"), job.get("owner"), attempt_id)) or not callable(prepare):
            raise ValueError("dispatch requires run, task, job, attempt, and prepare callback")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", str(attempt_id)):
            raise ValueError("attempt_id must be a safe unique identifier")
        workspace = project.parent.parent
        work_order = workspace / ".atlas" / "gen" / f"{attempt_id}.work-order.md"
        atomic_write_text(work_order, (
            f"Bound Git candidate: {job['candidate']}\n"
            f"Atlas project: {project.relative_to(workspace)}\n"
            f"Fishbone job: {job['id']}\n"
            f"Check: {job['check']}\n"
            "Write only the approved project outputs and verification files from the native task. "
            "Leave the Git candidate and files outside the Atlas project unchanged.\n"
        ))
        args = SimpleNamespace(bot=job["owner"].strip().lower(), workspace=str(workspace), job=job["id"],
            brief=str(project / "BRIEF.md"), work_order=str(work_order), input=None, tier=None,
            run_id=run_id, task_id=task_id, worktree=f"path:{workspace}", strict_worktree=True,
            route="Big", files_created=0, release_terminal=None, dry_run=False, json=True,
            coordinator_attempt=attempt_id, coordinator_prepare=prepare)
        if self.dispatch_command(args) != 0:
            raise RuntimeError("Scoped dispatch failed or its outcome is unknown; reconcile before retrying")

    def stop(self, dispatch_id):
        if not dispatch_id:
            raise ValueError("dispatch_id is required")
        result = self._call("worker-stop", "--dispatch", dispatch_id)
        # An acknowledged request is insufficient if the runtime cannot prove exit.
        if result.get("status") in ("stop_unknown", "unknown") or result.get("stopStatus") in ("stop_unknown", "unknown"):
            raise RuntimeError("Orca could not prove the worker stopped")
        return result

    def record_exit(self, project, terminal_handle):
        self.mark_terminal(project.parent.parent / ".atlas" / "receipts", terminal_handle, settled=True)
