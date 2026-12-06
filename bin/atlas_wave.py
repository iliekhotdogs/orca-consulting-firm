"""`atlas wave`: start every READY Fishbone job as a fresh native Orca worker, in parallel (RULES R-05..R-07)."""

import hashlib
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from uuid import uuid4

import atlas_bots as bots
import atlas_fishbone as fishbone
from atlas_io import atomic_write_text, file_lock

MAX_WAVE = 4
LEDGER = ".atlas/wave.json"


def model_vendor(agent, model=None):
    """Return the model vendor from the model ID first, falling back to agent."""
    m = (model or "").strip().lower()
    if m:
        if m.startswith(("gpt-", "o1", "o3", "o4")) or "codex" in m:
            return "openai"
        if m.startswith("claude-") or m in {"sonnet", "opus", "haiku"} or "claude" in m:
            return "anthropic"
        if m.startswith("gemini-") or "gemini" in m:
            return "google"
    a = (agent or "").strip().lower()
    if a == "codex":
        return "openai"
    if a == "claude":
        return "anthropic"
    if a in {"antigravity", "gemini"}:
        return "google"
    return a or "unknown"


def _active_attempts(jobs, started, retries):
    """Count recorded attempts that are still active toward the MAX_WAVE cap (R5)."""
    count = 0
    for ident, entry in started.items():
        if ident in retries:
            continue
        row = jobs.get(ident)
        if not row or row["status"] == "VERIFIED":
            continue
        if entry.get("state") == "not_started":
            continue
        if entry.get("liveness") == "exited":
            continue
        if entry.get("dispatch_status") == "completed" and entry.get("outcome") == "succeeded":
            continue
        count += 1
    return count


def _select_reviewer(prof, models, author_vendors):
    """Pick the first reviewer (agent, model) whose vendor is outside author_vendors (R6)."""
    tier = prof.get("model") or "review-xvendor"
    default_agent = prof.get("agent") or "antigravity"
    default_model = (
        bots.resolve_model(models, tier, default_agent)
        if default_agent in {"antigravity", "claude"}
        else None
    )
    candidates = [(default_agent, default_model)]
    if default_agent != "codex":
        candidates.append(("codex", None))
    claude_model = bots.resolve_model(models, tier, "claude")
    if default_agent != "claude" and claude_model:
        candidates.append(("claude", claude_model))
    for cand_agent, cand_model in candidates:
        if model_vendor(cand_agent, cand_model) not in author_vendors:
            return cand_agent, cand_model
    return None, None


def plan_wave(project: Path, kit_root: Path, only=None, started=None, retries=None):
    """Return (starts, skipped). Pure planning; no Orca calls."""
    state = fishbone.inspect(project)
    profiles = bots.load_all_bots(kit_root, include_optional=True)
    models = bots.load_models(kit_root)
    jobs = {job["id"]: job for job in state["jobs"]}
    started = started if started is not None else read_ledger(project / LEDGER)
    retries = retries or set()
    active_count = _active_attempts(jobs, started, retries)
    budget = max(0, MAX_WAVE - active_count)
    starts, skipped = [], []
    for job in state["jobs"]:
        ident = job["id"]
        if only and ident not in only:
            continue
        role = str(job.get("owner", "")).strip().lower()
        if job.get("requires"):
            skipped.append((ident, "unsupported authorization requirements in native wave"))
        elif job["status"] not in {"READY", "STALE"}:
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
            model = None
            if role == "gauge" and not job.get("agent") and job.get("needs"):
                author_vendors = set()
                for need in job["needs"]:
                    need_entry = started.get(need) or {}
                    need_job = jobs.get(need) or {}
                    need_role = str(need_job.get("owner", "")).strip().lower()
                    need_prof = profiles.get(need_role) or {}
                    need_agent = need_entry.get("agent") or need_job.get("agent") or need_prof.get("agent")
                    need_model = need_entry.get("model")
                    if not need_model and need_agent in {"antigravity", "claude"}:
                        need_model = bots.resolve_model(models, need_prof.get("model") or "balanced", need_agent)
                    author_vendors.add(model_vendor(need_agent, need_model))
                picked_agent, picked_model = _select_reviewer(prof, models, author_vendors)
                if not picked_agent:
                    vendors_str = ", ".join(sorted(author_vendors))
                    skipped.append((ident, f"no independent reviewer vendor (authors: {vendors_str}); create an owner gate"))
                    continue
                agent, model = picked_agent, picked_model
            elif agent in {"antigravity", "claude"}:
                tier = prof.get("model") or "balanced"
                model = bots.resolve_model(models, tier, agent)
                if agent == "antigravity" and not model:
                    raise ValueError(f"{ident}: model tier '{tier}' is not mapped for agent '{agent}' in models.yaml")
            if len(starts) >= budget:
                skipped.append((ident, f"active concurrency limit ({MAX_WAVE}) reached"))
                continue
            starts.append({"job": ident, "role": role, "agent": agent, "model": model})
    repo = repo_root(project)
    parallel = sum(s["role"] == "forge" for s in starts) > 1
    isolated_batch = parallel or any(
        entry.get("isolated") and ident in jobs and jobs[ident]["status"] != "VERIFIED"
        for ident, entry in started.items()
    ) or (sum(start["role"] == "forge" for start in starts) == 1 and any(
        ident in started and row["status"] != "VERIFIED" and row["owner"].strip().lower() == "forge"
        for ident, row in jobs.items()
    ))
    for start in starts:
        job = start["job"]
        if isolated_batch:
            # The first Git worktree is the registered repo, even in a linked checkout.
            raw_main = git(repo, "worktree", "list", "--porcelain", "-z").split("\0", 1)[0].removeprefix("worktree ")
            main = str(Path(raw_main).resolve())
            try:
                base = git(repo, "symbolic-ref", "--short", "HEAD")
            except subprocess.CalledProcessError:
                base = git(repo, "rev-parse", "HEAD")
            try:
                base_sha = git(repo, "rev-parse", "HEAD")
            except subprocess.CalledProcessError:
                base_sha = None
            start["isolated"] = True
            start["base_sha"] = base_sha
            start["worktree"] = ["--worktree", "new-top-level", "--repo", f"path:{main}",
                                 "--base-branch", base, "--name", job.lower()]
        else:
            start["isolated"] = False
            start["base_sha"] = None
            start["worktree"] = ["--worktree", f"path:{repo}"]
    return starts, skipped


def git(directory, *args):
    return subprocess.run(
        ["git", "-C", str(directory), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    ).stdout.rstrip("\n")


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
    result = subprocess.run(
        orca_command(orca, verb, *args),
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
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
        cmd += ["--spec-file", str(project / (entry.get("spec_path") or f"orders/{start['job']}.md")),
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


def _extract_worktree_path(payload):
    """Extract a local worktree path from Orca worker-start or worker-show payloads."""
    if not isinstance(payload, dict):
        return None
    wt_info = payload.get("worktree") if isinstance(payload.get("worktree"), dict) else {}
    for direct in (payload.get("worktreePath"), wt_info.get("path")):
        if isinstance(direct, str) and direct.strip():
            return direct.strip()
    worker = payload.get("worker") if isinstance(payload.get("worker"), dict) else {}
    projection = payload.get("projection") if isinstance(payload.get("projection"), dict) else {}
    workspace = projection.get("workspace") if isinstance(projection.get("workspace"), dict) else {}
    term_res = payload.get("terminalResource") if isinstance(payload.get("terminalResource"), dict) else {}
    for wt_id in (
        payload.get("worktreeId"),
        worker.get("worktreeId"),
        workspace.get("id"),
        term_res.get("worktreeId"),
    ):
        if isinstance(wt_id, str) and "::" in wt_id:
            candidate = wt_id.split("::", 1)[1].strip()
            if candidate and not candidate.startswith("workspace:"):
                return candidate
    return None


def _native_worktree_id(payload):
    return (payload.get("worktreeId") or (payload.get("worker") or {}).get("worktreeId")
            or ((payload.get("projection") or {}).get("workspace") or {}).get("id")
            or (payload.get("terminalResource") or {}).get("worktreeId"))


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
    recovered = {
        "run_id": run,
        "task_id": row["id"],
        "dispatch": latest,
        "dispatch_status": native.get("status"),
        "outcome": projection.get("outcome"),
        "liveness": (projection.get("liveness") or {}).get("verdict"),
        "assignee": native.get("assigneeHandle"),
    }
    wt_path = _extract_worktree_path(observation)
    wt_id = _native_worktree_id(observation)
    if wt_id:
        recovered["worktree_id"] = wt_id
    for key in ("worktree_path", "worktree_id"):
        if entry.get(key) and recovered.get(key) and entry[key] != recovered[key]:
            raise ValueError(f"{job}: recorded worker {key} changed")
    if wt_path:
        recovered["worktree_path"] = wt_path
    if entry.get("spec_digest"):
        spec = (row.get("spec") or "").strip().encode("utf-8")
        if hashlib.sha256(spec).hexdigest() != entry["spec_digest"]:
            raise ValueError(f"dispatch {latest} has a different review order")
    provider_model = (projection.get("provider") or {}).get("model")
    if provider_model:
        recovered["model"] = provider_model
    return recovered


def launch(cmd):
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as error:
        return 1, {}, "", str(error)
    return proc.returncode, decode_receipt(proc.stdout), proc.stdout.strip(), proc.stderr.strip()


def _project_route(project):
    brief = project / "BRIEF.md"
    if not brief.is_file():
        return ""
    text = brief.read_text(encoding="utf-8", errors="replace")
    match = re.search(
        r"^\s*-\s*\*\*(?:Active Route|Current Workflow Mode):\*\*\s*`?([^`\n]+)`?",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    return match.group(1).strip() if match else ""


def verify_plan_gate(project):
    """Require a non-blocking qa/PLAN.md before launching a Big wave (R-04)."""
    if _project_route(project).lower() != "big":
        return
    plan_doc = project / "qa" / "PLAN.md"
    if not plan_doc.is_file():
        raise ValueError(
            "Big route requires qa/PLAN.md before launching a wave "
            "(run Gauge plan check or pass --skip-plan-check)"
        )
    text = plan_doc.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        raise ValueError(
            "Big route requires a non-empty qa/PLAN.md before launching a wave "
            "(run Gauge plan check or pass --skip-plan-check)"
        )
    if re.search(r"\b(?:CHANGES_REQUIRED|ESCALATE_CIRCUIT_BREAKER)\b|^\s*Result:\s*FAIL\b", text, re.MULTILINE):
        raise ValueError(
            "qa/PLAN.md has a blocking/failing verdict; resolve findings before launching a wave "
            "(or pass --skip-plan-check)"
        )


def run_wave(project, kit_root, orca, only=None, retry=False, dry_run=False, item=None, review=None, skip_plan_check=False):
    if not review and not skip_plan_check:
        verify_plan_gate(project)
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

        starts, skipped = review(entries) if review else plan_wave(project, kit_root, only, entries, retries)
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
            if git(project, "status", "--porcelain", "--", ".", ":(exclude).atlas", ":(exclude).atlas-fishbone"):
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
            entry = {
                "run_id": bound,
                "request_id": request,
                "agent": start["agent"],
                "model": start.get("model"),
                "isolated": bool(start.get("isolated")),
                "base_sha": start.get("base_sha"),
                "state": "intent",
                "title": f"{job} [atlas:{request}]",
            }
            entry.update(start.get("review_binding") or {})
            if not start.get("review_binding"):
                evidence = project / fishbone.evidence_path(job)
                if evidence.is_file():
                    entry["prior_evidence"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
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
                    wt_info = response.get("worktree") if isinstance(response.get("worktree"), dict) else {}
                    wt_path = _extract_worktree_path(response)
                    wt_branch = response.get("branch") or wt_info.get("branch")
                    if _native_worktree_id(response):
                        entry["worktree_id"] = _native_worktree_id(response)
                    if wt_path:
                        entry["worktree_path"] = wt_path
                    if wt_branch:
                        entry["branch"] = wt_branch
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


def _is_ancestor(repo, ancestor, descendant):
    proc = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", ancestor, descendant],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return proc.returncode == 0


def _resolve_worker_commit(repo, entry, ref=None):
    pinned = (entry.get("integration") or {}).get("worker_sha")
    if pinned:
        worker_sha = git(repo, "rev-parse", "--verify", f"{pinned}^{{commit}}")
    else:
        wt = worker_worktree(repo, entry)
        worker_sha = git(wt, "rev-parse", "HEAD")
    if ref and git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}") != worker_sha:
        raise ValueError("Supplied ref does not identify the recorded worker commit")
    return worker_sha


def worker_worktree(repo, entry):
    if not entry.get("worktree_path"):
        raise ValueError("Orca did not establish the worker worktree")
    wt = Path(entry["worktree_path"]).resolve()
    if wt == repo or repo_root(wt) != wt:
        raise ValueError("Recorded worker worktree does not identify a separate Git checkout")
    common = ("rev-parse", "--path-format=absolute", "--git-common-dir")
    if git(wt, *common) != git(repo, *common):
        raise ValueError("Recorded worker worktree belongs to a different repository")
    branch = git(wt, "symbolic-ref", "--short", "HEAD")
    if entry.get("branch") and branch != entry["branch"]:
        raise ValueError("Recorded worker worktree changed branches")
    return wt


def integrate_job(project: Path, job_id: str, orca: str, verify_handoff, ref=None):
    """Durable, idempotent wake handler for one completed job (R1, R2)."""
    path = project / LEDGER
    repo = repo_root(project)
    with file_lock(path):
        entries = read_ledger(path)

        def save():
            atomic_write_text(path, json.dumps(entries, indent=2) + "\n")

        state = fishbone.inspect(project)
        rows = {row["id"]: row for row in state["jobs"]}
        if job_id not in rows:
            raise ValueError(f"Unknown job: {job_id}")
        entry = entries.get(job_id)
        if rows[job_id].get("requires") or rows[job_id]["status"] == "BLOCKED":
            raise ValueError(f"{job_id}: unmet prerequisites or unsupported authorization requirements")
        if rows[job_id]["status"] == "VERIFIED":
            if entry is not None:
                integ = dict(entry.get("integration") or {})
                if integ.get("state") != "closed":
                    integ["state"] = "closed"
                    entry["integration"] = integ
                    save()
            return {
                "job": job_id,
                "dispatch": entry.get("dispatch") if entry else None,
                "merged": False,
                "closed": False,
                "already_verified": True,
                "integration": entry.get("integration") if entry else {"state": "closed"},
            }
        if not entry:
            raise ValueError(f"{job_id}: no recorded attempt in {LEDGER}")

        # 1. Observe positive lifecycle evidence (R1).
        native = recover_dispatch(orca, project, job_id, entry)
        entry.update(native)
        entry.pop("blocker", None)
        save()
        if not (native["dispatch_status"] == "completed" and native["outcome"] == "succeeded"):
            raise ValueError(
                f"{job_id}: dispatch {native['dispatch']} is not completed/succeeded "
                f"(status={native['dispatch_status']}, outcome={native['outcome']})"
            )

        merged = False
        isolated = bool(entry.get("isolated"))
        if ref and not isolated:
            raise ValueError("An explicit ref requires an isolated worker attempt")
        integ = dict(entry.get("integration") or {})
        if isolated:
            # 2. Pin worker commit and verify base_sha ancestry before touching Git (R2.2, R4).
            worker_sha = _resolve_worker_commit(repo, entry, ref=ref)
            if not entry.get("branch"):
                entry["branch"] = git(worker_worktree(repo, entry), "symbolic-ref", "--short", "HEAD")
            base_sha = entry.get("base_sha")
            if base_sha and not _is_ancestor(repo, base_sha, worker_sha):
                raise ValueError(
                    f"{job_id}: worker commit {worker_sha[:12]} does not descend from pinned base {base_sha[:12]}"
                )
            if not _is_ancestor(repo, worker_sha, "HEAD"):
                wt = worker_worktree(repo, entry)
                if git(wt, "rev-parse", "HEAD") != worker_sha or git(wt, "status", "--porcelain"):
                    raise ValueError(f"{job_id}: worker checkout differs from its committed output")
                worker_project = wt / project.relative_to(repo)
                proof = fishbone.verification_proof(worker_project, job_id, verify_handoff,
                                                     native["dispatch"], state=state)
                if entry.get("prior_evidence") == proof["files"][fishbone.evidence_path(job_id)]:
                    raise ValueError(f"{job_id}: refresh evidence from the recorded attempt")
                evidence = (worker_project / fishbone.evidence_path(job_id)).relative_to(wt).as_posix()
                if not git(wt, "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", worker_sha, "--", evidence):
                    raise ValueError(f"{job_id}: worker commit did not refresh its check evidence")
            if integ.get("state") not in {"merged", "closed"}:
                integ.update(state="pinned", worker_sha=worker_sha)
                entry["integration"] = integ
                save()

            # 3. Merge exact SHA idempotently (R2.3).
            if _is_ancestor(repo, worker_sha, "HEAD"):
                integ.setdefault("merged_by", "already-ancestor")
                integ["state"] = "merged"
                integ["worker_sha"] = worker_sha
                entry["integration"] = integ
                save()
            else:
                try:
                    proj_rel = project.resolve().relative_to(repo).as_posix()
                except ValueError:
                    proj_rel = ""
                excludes = [":(exclude).atlas"]
                if proj_rel and proj_rel != ".":
                    excludes.extend([f":(exclude){proj_rel}/.atlas", f":(exclude){proj_rel}/.atlas-fishbone"])
                else:
                    excludes.append(":(exclude).atlas-fishbone")
                dirty = git(repo, "status", "--porcelain", "--", ".", *excludes)
                if dirty:
                    raise ValueError(f"{job_id}: checkout has uncommitted changes before merge")
                git(repo, "merge", "--no-ff", "--no-edit", worker_sha)
                merge_commit = git(repo, "rev-parse", "HEAD")
                integ.update(state="merged", worker_sha=worker_sha, merge_commit=merge_commit, merged_by="git-merge")
                entry["integration"] = integ
                save()
                merged = True

        # 4. Mechanical Fishbone close (R2.4).
        refreshed = fishbone.inspect(project)
        refreshed_row = next(r for r in refreshed["jobs"] if r["id"] == job_id)
        closed = False
        if refreshed_row["status"] != "VERIFIED":
            evidence = project / fishbone.evidence_path(job_id)
            if entry.get("prior_evidence") and fishbone.read_digest(evidence) == entry["prior_evidence"]:
                raise ValueError(f"{job_id}: refresh evidence from the recorded attempt")
            fishbone.record_verification(project, job_id, verify_handoff, attempt=native["dispatch"])
            closed = True
        integ["state"] = "closed"
        entry["integration"] = integ
        save()
        return {
            "job": job_id,
            "dispatch": native["dispatch"],
            "liveness": native["liveness"],
            "merged": merged,
            "closed": closed,
            "already_verified": False,
            "integration": integ,
        }


def cleanup_worktrees(project: Path, orca: str, only=None):
    """Remove merged worker worktrees only when liveness is proven exited (R1)."""
    path = project / LEDGER
    repo = repo_root(project)
    removed, skipped, blockers = [], [], []
    with file_lock(path):
        entries = read_ledger(path)

        def save():
            atomic_write_text(path, json.dumps(entries, indent=2) + "\n")

        for job_id, entry in entries.items():
            if only and job_id not in only:
                continue
            if not entry.get("isolated") or not entry.get("worktree_path"):
                continue
            integ = dict(entry.get("integration") or {})
            if integ.get("cleaned_up"):
                skipped.append((job_id, "already cleaned up"))
                continue
            worker_sha = integ.get("worker_sha")
            if integ.get("state") != "closed" or not worker_sha or not _is_ancestor(repo, worker_sha, "HEAD"):
                blockers.append((job_id, "integration not closed or worker commit not in HEAD"))
                continue
            try:
                native = recover_dispatch(orca, project, job_id, entry)
            except (OSError, ValueError) as error:
                blockers.append((job_id, f"cannot verify worker exit: {error}"))
                continue
            if native["liveness"] != "exited":
                blockers.append((job_id, f"worker {native['dispatch']} liveness is '{native['liveness']}', not exited"))
                save()
                continue
            try:
                identity = entry.get("worktree_id")
                if not identity or identity != native.get("worktree_id"):
                    raise ValueError("cannot confirm native worktree identity")
                if native.get("worktree_path") != entry["worktree_path"]:
                    raise ValueError("native worktree path changed")
                wt = worker_worktree(repo, entry)
                if not entry.get("branch") or git(wt, "rev-parse", "HEAD") != worker_sha or git(wt, "status", "--porcelain"):
                    raise ValueError("worktree branch, tip or cleanliness changed")
                for other_job, other in entries.items():
                    if other_job != job_id and (other.get("worktree_id") == identity
                                                or other.get("worktree_path") == str(wt)):
                        occupant = recover_dispatch(orca, project, other_job, other)
                        if occupant["liveness"] != "exited":
                            raise ValueError(f"{other_job} may still occupy the worktree")
                terminal_list = subprocess.run(
                    [orca, "terminal", "list", "--environment", "local", "--worktree", f"id:{identity}", "--json"],
                    capture_output=True, text=True, check=True,
                )
                receipt = decode_receipt(terminal_list.stdout)
                inventory = receipt.get("result") or {}
                if receipt.get("ok") is not True or inventory.get("terminals") != [] or inventory.get("truncated"):
                    raise ValueError("worktree has live terminals or occupancy is unknown")
            except (OSError, ValueError, subprocess.CalledProcessError) as error:
                blockers.append((job_id, str(error)))
                continue
            proc = subprocess.run(
                [orca, "worktree", "rm", "--environment", "local", "--worktree", f"id:{identity}",
                 "--delete-branch", "--json"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            if proc.returncode != 0:
                detail = proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"
                blockers.append((job_id, f"worktree rm failed: {detail}"))
                save()
                continue
            integ["cleaned_up"] = True
            entry["integration"] = integ
            save()
            removed.append({"job": job_id, "worktree": entry["worktree_path"], "dispatch": native["dispatch"]})
    return {"removed": removed, "skipped": skipped, "blockers": blockers}


def resume_project(project: Path, kit_root: Path, orca: str, verify_handoff, refs=None, dry_run=False, item=None, skip_plan_check=False):
    """Idempotent wake/restart sweep: integrate completed jobs, then start newly READY jobs (R3)."""
    refs = refs or {}
    path = project / LEDGER
    entries = read_ledger(path)
    state = fishbone.inspect(project)
    integrated, blockers = [], []
    for row in state["jobs"]:
        job_id = row["id"]
        if row["status"] == "VERIFIED" or job_id not in entries:
            continue
        entry = entries[job_id]
        if entry.get("state") == "not_started":
            continue
        try:
            native = recover_dispatch(orca, project, job_id, entry)
        except (OSError, ValueError) as error:
            blockers.append((job_id, str(error)))
            continue
        if native["dispatch_status"] == "completed" and native["outcome"] == "succeeded":
            try:
                if dry_run:
                    integrated.append({"job": job_id, "dispatch": native["dispatch"], "planned": True})
                else:
                    integrated.append(integrate_job(project, job_id, orca, verify_handoff, ref=refs.get(job_id)))
            except (OSError, ValueError, subprocess.CalledProcessError) as error:
                blockers.append((job_id, str(error)))
    wave_result = run_wave(project, kit_root, orca, dry_run=dry_run, item=item, skip_plan_check=skip_plan_check)
    blockers.extend(wave_result.get("blockers") or [])
    state = fishbone.inspect(project)
    if state["complete"]:
        next_action = "All jobs verified. Finish the outcome or check final approval."
    elif any(result.get("dispatch") for result in wave_result["results"]):
        next_action = "Wait for the dispatched workers."
    else:
        pending = {row["id"] for row in state["jobs"] if row["status"] != "VERIFIED"}
        reasons = [f"{job}: {reason}" for job, reason in wave_result["skipped"] if job in pending]
        next_action = "Jobs remain open. " + " | ".join(reasons or ["Inspect the pending attempts."])
    return {"integrated": integrated, "wave": wave_result, "blockers": blockers, "next": next_action}
