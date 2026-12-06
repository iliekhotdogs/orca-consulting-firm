"""Per-run mechanical watcher (P1a): settles, integrates and dispatches without any model call.

It wakes the Atlas coordinator once per judgment step and exits when nothing is left to watch.
It installs nothing: it is a detached child process of the `atlas` CLI.
"""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import atlas_wave as wave
from atlas_io import append_jsonl, fault, file_lock

DEFAULT_BACKOFF = (15.0, 30.0, 60.0, 120.0)
DEFAULT_TIMEOUT_S = 6 * 60 * 60
LOG = ".atlas/watch.log"


def backoff_schedule():
    raw = os.environ.get("ATLAS_WATCH_BACKOFF")
    if raw:
        return tuple(float(part) for part in raw.split(",") if part.strip())
    return DEFAULT_BACKOFF


def timeout_s():
    return float(os.environ.get("ATLAS_WATCH_TIMEOUT_S", DEFAULT_TIMEOUT_S))


def pid_alive(pid):
    try:
        pid = int(pid)
    except (ValueError, TypeError):
        return False
    if sys.platform == "win32":
        # os.kill(pid, 0) terminates the process on Windows; ask for its exit code instead.
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(kernel32.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def watcher_running(run):
    owner = run.get("watcher") or {}
    return (owner.get("hostname") == socket.gethostname() and pid_alive(owner.get("pid"))
            and time.time() - float(owner.get("started_at", 0)) < timeout_s())


def spawn(project, atlas_bin, *, disabled=False):
    """Start one detached watcher for the project unless disabled, halted, or already running."""
    if disabled or os.environ.get("ATLAS_NO_WATCH") == "1" or wave.halt_status(project):
        return None
    if not (project / wave.LEDGER).exists():
        return None
    try:
        if watcher_running(wave.read_run(project)):
            return None
    except (OSError, ValueError):
        return None
    log_path = project / LOG
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as log:
        proc = subprocess.Popen(
            [sys.executable, str(atlas_bin), "watch", str(project)],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log, close_fds=True, start_new_session=True,
        )
    return proc.pid


def _claim_watcher(project, run_id):
    """Record this process as the run's single watcher. Return False if another live one owns it."""
    with file_lock(project / wave.LEDGER):
        run = wave.read_run(project)
        owner = run.get("watcher") or {}
        if owner.get("pid") != os.getpid() and watcher_running(run):
            return False
        run["watcher"] = {"pid": os.getpid(), "started_at": time.time(), "run_id": run_id,
                          "hostname": socket.gethostname()}
        wave.write_run(project, run)
        return True


def _release_watcher(project):
    with file_lock(project / wave.LEDGER):
        run = wave.read_run(project)
        if (run.get("watcher") or {}).get("pid") == os.getpid():
            run.pop("watcher")
            wave.write_run(project, run)


def recorded_run(project):
    runs = {entry.get("run_id") for entry in wave.read_ledger(project / wave.LEDGER).values() if entry.get("run_id")}
    return next(iter(runs)) if len(runs) == 1 else None


def send_wake(project, orca, run_id, step):
    """Wake the coordinator once per judgment key. Never resend an intent, sent or ambiguous claim."""
    key = step["key"]
    with file_lock(project / wave.LEDGER):
        run = wave.read_run(project)
        wakes = run.setdefault("wakes", {})
        if key in wakes:
            return wakes[key]["state"], False
        wakes[key] = {"state": "intent", "at": time.time(), "request_id": str(uuid4())}
        wave.write_run(project, run)
    fault("after_wake_intent")
    try:
        # Orca never wakes a coordinator for status mail; a handoff asks it to act.
        wave.read_orca(orca, "send", "--to", f"run:{run_id}", "--type", "handoff",
                       "--subject", f"atlas: {step['kind']} {project.name}",
                       "--body", f"Run: atlas resume {project} --json",
                       "--retry-request", wakes[key]["request_id"])
        outcome = "sent"
    except (OSError, ValueError):
        outcome = "ambiguous"
    with file_lock(project / wave.LEDGER):
        run = wave.read_run(project)
        run.setdefault("wakes", {}).setdefault(key, {})["state"] = outcome
        wave.write_run(project, run)
    return outcome, True


def watch(project, kit_root, orca, verify_handoff, *, sleep=time.sleep, clock=time.monotonic):
    """Run the mechanical loop until delivery, cancel, timeout, or nothing is left to watch."""
    run_id = recorded_run(project)
    if wave.halt_status(project):
        return "halted"
    if not _claim_watcher(project, run_id):
        return "duplicate"
    schedule = backoff_schedule()
    started = clock()
    index = 0
    reason = None
    try:
        while reason is None:
            if wave.halt_status(project):
                reason = "halted"
                break
            if clock() - started > timeout_s():
                reason = "timeout"
                break
            try:
                result = wave.resume_project(project, kit_root, orca, verify_handoff)
            except (OSError, ValueError, subprocess.CalledProcessError) as error:
                append_jsonl(project / LOG, {"ts": time.time(), "error": str(error), "exit": "error"})
                reason = "error"
                break
            changed = result["status"] == "progressed"
            step = result.get("judgment")
            wake = None
            if step and (run_id or recorded_run(project)):
                run_id = run_id or recorded_run(project)
                wake, _sent = send_wake(project, orca, run_id, step)
            if result["status"] in {"delivered", "canceled"}:
                reason = "halted"
            elif not result["active"]:
                reason = "judgment" if step else "idle"
            if changed:
                index = 0
            delay = schedule[min(index, len(schedule) - 1)]
            index += 1
            append_jsonl(project / LOG, {"ts": time.time(), "changed": changed, "status": result["status"],
                                         "judgment": step and step["key"], "wake": wake,
                                         "active": result["active"],
                                         "next_sleep": None if reason else delay, "exit": reason})
            if reason is None:
                sleep(delay)
    finally:
        _release_watcher(project)
    return reason


def main(project, kit_root, orca, verify_handoff):
    reason = watch(Path(project).resolve(), kit_root, orca, verify_handoff)
    print(json.dumps({"watch": "exited", "reason": reason}))
    return 0
