"""Plan a local Forge merge for Atlas and validate a reconciliation candidate.

Atlas owns event handling, persistent receipts, Orca calls, and integration.
Planning writes Git objects only. This module never moves a branch ref.
"""

import os
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from string import Template


KIT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ForgeChange:
    job: str
    ref: str
    dispatch: str
    handoff: str
    check: str


@dataclass(frozen=True)
class MechanicalProcedure:
    document: str
    paths: tuple[str, ...]
    regenerate: str
    check: str


def _git(repo, *args, accepted=(0,)):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True,
    )
    if result.returncode not in accepted:
        detail = os.fsdecode(result.stderr or result.stdout).strip()
        raise ValueError(f"git {args[0]} failed ({result.returncode}): {detail}")
    return result


def _commit(repo, ref):
    return _git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").stdout.decode().strip()


def _tracked_document(repo, commit, path):
    relative = PurePosixPath(path)
    if not path or relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"Expected a repository-relative document path: {path!r}")
    if _git(repo, "cat-file", "-t", f"{commit}:{path}").stdout.strip() != b"blob":
        raise ValueError(f"Expected a document at {commit}:{path}")


def plan_merge(repo, left, right, integration_check, *, target="HEAD", mechanical=None):
    """Return a JSON-ready plan for two Forge changes. Target already includes left."""
    first, incoming = (_commit(repo, side.ref) for side in (left, right))
    current = _commit(repo, target)
    _git(repo, "merge-base", "--is-ancestor", first, current)
    probe = _git(repo, "merge-tree", "--write-tree", "--name-only", "-z", "--no-messages",
                 current, incoming, accepted=(0, 1))
    plan = {"parents": [current, incoming], "route": "ordinary"}
    if probe.returncode == 0:
        return plan

    tree, *paths = os.fsdecode(probe.stdout).split("\0")
    paths = sorted(set(filter(None, paths)))
    if not tree or not paths:
        raise ValueError("Git reported a conflict without a merge tree and affected paths")
    if not all((left.dispatch, right.dispatch)) or left.dispatch == right.dispatch:
        raise ValueError("Expected distinct original Forge dispatches")
    if not all(check.strip() for check in (left.check, right.check, integration_check)):
        raise ValueError("Reconciliation requires both Forge checks and an integration check")
    base = _git(repo, "merge-base", first, incoming).stdout.decode().strip()
    changes = []
    for side, tip in ((left, first), (right, incoming)):
        _tracked_document(repo, tip, side.handoff)
        changes.append({"job": side.job, "commit": tip, "handoff": side.handoff,
                        "check": side.check, "base": base})
    plan.update(merge_tree=tree, paths=paths, changes=changes, integration_check=integration_check)
    if mechanical and set(paths) <= set(mechanical.paths):
        _tracked_document(repo, base, mechanical.document)
        document = os.fsdecode(_git(repo, "show", f"{base}:{mechanical.document}").stdout)
        if not all(command.strip() and command in document
                   for command in (mechanical.regenerate, mechanical.check)):
            raise ValueError("Mechanical procedure must document its regeneration command and check")
        plan.update(route="mechanical", procedure={"document": mechanical.document, "commit": base,
                                                  "regenerate": mechanical.regenerate, "check": mechanical.check})
        return plan
    plan.update(route="reconcile", worker={"role": "forge", "agent": "codex", "fresh": True,
                                          "excluded_dispatches": [left.dispatch, right.dispatch]})
    return plan


def render_order(plan, *, kit_root=KIT_ROOT):
    """Render the curated work order for Atlas to supply to a fresh native worker."""
    if plan["route"] != "reconcile":
        raise ValueError("Only substantive conflicts need a reconciliation work order")
    inputs = []
    for change in plan["changes"]:
        handoff = shlex.quote(f'{change["commit"]}:{change["handoff"]}')
        inputs.append(
            f'- {change["job"]} handoff: `git show {handoff}`\n'
            f'  - Branch diff: `git diff {change["base"]} {change["commit"]} --`\n'
            f'  - Branch check: `{change["check"]}`'
        )
    template = Template((kit_root / "templates" / "RECONCILIATION.md").read_text(encoding="utf-8"))
    return template.substitute(
        forge=kit_root / "bots" / "forge.yaml", inputs="\n".join(inputs),
        paths="\n".join(f"- `{path}`" for path in plan["paths"]),
        target=plan["parents"][0], incoming=plan["parents"][1],
        integration_check=plan["integration_check"],
    )


def _require_clean(repo, commit):
    if _commit(repo, "HEAD") != commit or _git(repo, "status", "--porcelain=v1").stdout:
        raise ValueError("Expected the same candidate commit in a clean, isolated checkout")


def _check_scope(repo, plan, tree):
    changed = _git(repo, "diff", "--name-only", "--no-renames", "-z",
                   plan["merge_tree"], tree, "--").stdout
    extra = set(filter(None, os.fsdecode(changed).split("\0"))) - set(plan["paths"])
    if extra:
        raise ValueError(f"Candidate edited paths outside conflict paths: {', '.join(sorted(extra))}")


def _run(repo, command):
    result = subprocess.run(
        command, cwd=repo, shell=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=120,
    )
    if result.returncode:
        output = result.stderr.strip() or result.stdout.strip()
        raise ValueError(f"Command failed ({result.returncode}): {command}\n{output}")


def _pathspecs(plan):
    return [f":(top,literal){path}" for path in plan["paths"]]


def regenerate_mechanical(repo, plan):
    """Regenerate and stage a documented mechanical merge in Atlas's isolated checkout."""
    if plan["route"] != "mechanical" or [_commit(repo, ref) for ref in ("HEAD", "MERGE_HEAD")] != plan["parents"]:
        raise ValueError("Expected the planned mechanical merge in progress")
    _run(repo, plan["procedure"]["regenerate"])
    _git(repo, "add", "-A", "--", *_pathspecs(plan))
    staged = _git(repo, "write-tree").stdout.decode().strip()
    _check_scope(repo, plan, staged)
    _git(repo, "diff", "--quiet", "--")
    if _git(repo, "ls-files", "--others", "--exclude-standard", "-z").stdout:
        raise ValueError("Regeneration left untracked paths outside the merge")
    return staged


def require_fresh_worker(plan, dispatch, agent):
    worker = plan.get("worker")
    if not worker or not dispatch or dispatch in worker["excluded_dispatches"] or agent != worker["agent"]:
        raise ValueError("Expected a fresh Codex Forge dispatch")


def verify_candidate(repo, plan, dispatch=None, *, agent="codex", expected_commit=None, expected_tree=None):
    """Check the candidate at HEAD in its isolated checkout; return the pinned review input."""
    checks = []
    if plan["route"] == "mechanical":
        checks.append(plan["procedure"]["check"])
    else:
        require_fresh_worker(plan, dispatch, agent)
    candidate = _commit(repo, "HEAD")
    if expected_commit and candidate != expected_commit:
        raise ValueError("Candidate checkout does not match the reported commit")
    if expected_tree and _git(repo, "show", "-s", "--format=%T", candidate).stdout.decode().strip() != expected_tree:
        raise ValueError("Candidate tree does not match the staged mechanical regeneration")
    _require_clean(repo, candidate)
    parents = _git(repo, "show", "-s", "--format=%P", candidate).stdout.decode().split()
    if parents != plan["parents"]:
        raise ValueError("Candidate must be a merge of the exact two planned parents, in order")
    _check_scope(repo, plan, candidate)
    for parent in parents:
        # Reject leftover conflict markers without imposing a new whitespace policy.
        _git(repo, "-c", "core.whitespace=-trailing-space,-space-before-tab", "diff", "--check",
             parent, candidate, "--", *_pathspecs(plan))

    checks.extend(change["check"] for change in plan["changes"])
    checks.append(plan["integration_check"])
    for command in checks:
        _run(repo, command)
        _require_clean(repo, candidate)
    return {"candidate": candidate, "checks": checks, "review": {"role": "gauge", "agent": "antigravity"}}


def owner_gate(plan, task_id, report):
    """Build a blocking Orca gate request; Atlas persists it and submits it once."""
    if plan["route"] != "reconcile" or not task_id:
        raise ValueError("An owner gate needs a substantive conflict and an Orca task")
    question = report["question"].strip()
    alternatives = [{key: item[key].strip() for key in ("option", "impact")} for item in report["alternatives"]]
    labels = {item["option"].casefold() for item in alternatives}
    if not question or len(labels) < 2 or len(labels) != len(alternatives) or not all(
        item["option"] and item["impact"] for item in alternatives
    ):
        raise ValueError("An owner gate needs one question and distinct alternatives with impacts")
    jobs = " and ".join(change["job"] for change in plan["changes"])
    paths = ", ".join(plan["paths"])
    context = [f"{question}\n\nMerge of {jobs} is blocked on {paths}.\n"]
    context.extend(f'{item["option"]}: {item["impact"]}' for item in alternatives)
    full_question = "\n".join(context)
    return {"state": "awaiting_owner", "parents": plan["parents"], "alternatives": alternatives,
            "question": full_question, "argv": ["gate-create", "--task", task_id, "--question", full_question]}
