"""`atlas wave`: start every READY Fishbone job as a fresh native Orca worker, in parallel (RULES R-05..R-07)."""

import json
import subprocess
from pathlib import Path

import atlas_bots as bots
import atlas_fishbone as fishbone
from atlas_io import locked_update_json

MAX_WAVE = 4
LEDGER = ".atlas/wave.json"


def plan_wave(project: Path, kit_root: Path, only=None, retry=False):
    """Return (starts, skipped). Pure planning; no Orca calls."""
    state = fishbone.inspect(project)
    profiles = bots.load_all_bots(kit_root, include_optional=True)
    models = bots.load_models(kit_root)
    jobs = {job["id"]: job for job in state["jobs"]}
    ledger_path = project / LEDGER
    started = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.is_file() else {}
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
        elif ident in started and not retry:
            skipped.append((ident, f"already started ({started[ident].get('dispatch') or 'unknown dispatch'}); pass --retry after checking worker-list"))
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
    # Parallel Forge jobs share a repo: give each its own child worktree; a lone builder works in place.
    # Resolve the target repo from the project dir, not the coordinator's cwd (a bot chat's cwd is its home folder).
    repo = repo_root(project)
    forge_count = sum(1 for s in starts if s["role"] == "forge")
    for s in starts:
        if s["role"] == "forge" and forge_count > 1:
            s["worktree"] = ["--worktree", "new-top-level", "--repo", f"path:{repo}", "--name", s["job"].lower()]
        else:
            s["worktree"] = ["--worktree", f"path:{repo}"]
    return starts, skipped


def repo_root(project: Path) -> Path:
    try:
        out = subprocess.run(["git", "-C", str(project), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, check=True).stdout.strip()
        return Path(out).resolve()
    except (OSError, subprocess.CalledProcessError):
        raise ValueError(f"{project} is not inside a git repo; run `git init` in the target repo first")


def find_dispatch_id(node):
    """Pull the dispatch id out of a worker-start receipt without depending on its exact nesting."""
    if isinstance(node, dict):
        for key in ("dispatchId", "dispatch_id"):
            if isinstance(node.get(key), str):
                return node[key]
        if isinstance(node.get("dispatch"), dict) and isinstance(node["dispatch"].get("id"), str):
            return node["dispatch"]["id"]
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            found = find_dispatch_id(item)
            if found:
                return found
    return None


def command(orca: str, project: Path, start: dict):
    cmd = [orca, "orchestration", "worker-start", "--environment", "local", "--json",
           "--agent", start["agent"], "--spec-file", str(project / "orders" / f"{start['job']}.md"),
           "--task-title", start["job"], *start["worktree"]]
    if start.get("model"):
        cmd += ["--model", start["model"]]
    return cmd


def run_wave(project: Path, kit_root: Path, orca: str, only=None, retry=False, dry_run=False):
    starts, skipped = plan_wave(project, kit_root, only, retry)
    if not dry_run and any("new-top-level" in s["worktree"] for s in starts):
        # New worktrees branch from HEAD; an uncommitted plan would be invisible to those workers.
        dirty = subprocess.run(["git", "-C", str(project), "status", "--porcelain", "--", ".", ":(exclude).atlas"],
                               capture_output=True, text=True).stdout.strip()
        if dirty:
            raise ValueError(f"Commit the project folder first so worker worktrees can see it: "
                             f"git -C {repo_root(project)} add {project} && git -C {repo_root(project)} commit -m 'atlas: plan {project.name}'")
    cmds = [command(orca, project, s) for s in starts]
    results = []
    if not dry_run and cmds:
        procs = [subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for c in cmds]
        for start, proc in zip(starts, procs):
            out, err = proc.communicate()
            try:
                dispatch = find_dispatch_id(json.loads(out))
            except ValueError:
                dispatch = None
            results.append({**start, "exit": proc.returncode, "dispatch": dispatch,
                            "receipt": (out or "").strip()[-2000:], "stderr": (err or "").strip()[-1000:]})
        # Record every attempt, even failed or unparsed ones, so a re-run never double-starts blindly.
        (project / ".atlas").mkdir(exist_ok=True)
        locked_update_json(project / LEDGER, dict, lambda cur: {**cur, **{
            r["job"]: {"dispatch": r["dispatch"], "agent": r["agent"], "exit": r["exit"]} for r in results}})
    return {"starts": starts, "commands": cmds, "results": results, "skipped": skipped, "dry_run": dry_run}
