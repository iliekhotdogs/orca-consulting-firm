"""Local reconciliation state for the native Atlas wake workflow."""

import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

import atlas_reconciliation as merge
from atlas_io import atomic_write_text, file_lock
from atlas_wave import git


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _plan(args, state):
    inputs = _read(args.input)
    repo = args.repo.resolve()
    if state is None:
        recipe = merge.MechanicalProcedure(**inputs["mechanical"]) if inputs.get("mechanical") else None
        plan = merge.plan_merge(repo, merge.ForgeChange(**inputs["left"]), merge.ForgeChange(**inputs["right"]),
                               inputs["integration_check"], target=inputs.get("target", "HEAD"), mechanical=recipe)
        state = {"inputs": inputs, "repo": str(repo), "plan": plan}
        if plan["route"] == "reconcile":
            run = inputs.get("run_id")
            if not run:
                raise ValueError("A reconciliation launch needs the exact Orca run_id in the input")
            request = str(uuid4())
            raw_reg = git(repo, "worktree", "list", "--porcelain", "-z").split("\0", 1)[0].removeprefix("worktree ")
            registered_repo = str(Path(raw_reg).resolve())
            state["launch"] = {"run": run, "request": request,
                               "title": f'Reconcile {inputs["right"]["job"]} [atlas:{request}]',
                               "repo_selector": f"path:{registered_repo}", "worktree_name": f"forge-merge-{request[:12]}",
                               "order": str(args.state.with_suffix(".order.md")),
                               "order_text": merge.render_order(plan)}
    elif state["inputs"] != inputs or state["repo"] != str(repo):
        raise ValueError("This reconciliation state already records different inputs")
    if "launch" in state:
        order = Path(state["launch"]["order"])
        text = state["launch"]["order_text"]
        if not order.exists() or order.read_text(encoding="utf-8") != text:
            atomic_write_text(order, text)
    return state


def _bind(args, state):
    worker = {"run": args.run, "task": args.task, "dispatch": args.dispatch, "agent": args.agent}
    if state.get("worker") and state["worker"] != worker:
        raise ValueError("Reconciliation is already bound to a different Orca dispatch")
    if args.run != state["launch"]["run"]:
        raise ValueError("Orca dispatch does not belong to the planned run")
    merge.require_fresh_worker(state["plan"], args.dispatch, args.agent)
    state["worker"] = worker
    return state


def _bound_worker(state, dispatch):
    worker = state.get("worker")
    if not worker or not dispatch or worker["dispatch"] != dispatch:
        raise ValueError("Expected the exact recorded reconciliation dispatch")
    return worker


def _gate(args, state):
    worker = _bound_worker(state, args.dispatch)
    report = _read(args.report)
    if "gate" in state:
        prior = state["gate"]
        if prior["report"] != report or prior["message"] != args.message:
            raise ValueError("This reconciliation already has a different owner gate request")
        return state
    if "verification" in state:
        raise ValueError("This candidate is already verified")
    gate = merge.owner_gate(state["plan"], worker["task"], report)
    options = [choice["option"] for choice in gate["alternatives"]]
    gate["argv"] += ["--options", json.dumps(options), "--retry-request", str(uuid4())]
    state["gate"] = {**gate, "report": report, "message": args.message}
    return state


def _decision(args, state):
    gate = state["gate"]
    worker = state["worker"]
    receipt = _read(args.gates)
    result = receipt.get("result") or {}
    if receipt.get("ok") is not True or result.get("runId") != worker["run"]:
        raise ValueError("Owner gate receipt does not identify the recorded Orca run")
    matches = [row for row in result["gates"] if row.get("task_id") == worker["task"]
               and row.get("question") == gate["question"]]
    if len(matches) != 1 or not matches[0].get("id") or gate.get("id", matches[0]["id"]) != matches[0]["id"]:
        raise ValueError("Owner gate lookup did not return one exact gate for the recorded task and question")
    native = matches[0]
    gate["id"] = native["id"]
    if native["status"] == "pending" and "decision" not in state:
        return state
    labels = {option["option"] for option in gate["alternatives"]}
    option = (native.get("resolution") or "").strip()
    if native["status"] != "resolved" or option not in labels:
        raise ValueError("Expected the resolved Orca gate with one of the recorded owner choices")
    prior = state.get("decision")
    checks = _read(args.checks) if args.checks else (prior["checks"] if prior else {})
    allowed = {change["job"] for change in state["plan"]["changes"]} | {"integration_check"}
    if not isinstance(checks, dict) or checks.keys() - allowed or not all(
        isinstance(command, str) and command.strip() for command in checks.values()
    ):
        raise ValueError("Revised checks must map planned job IDs or integration_check to commands")
    decision = {"gate": native["id"], "option": option, "checks": checks}
    if prior and any(prior[key] != value for key, value in decision.items()):
        raise ValueError("This reconciliation already records a different owner decision")
    gate["state"] = "resolved"
    state["decision"] = prior or {**decision, "reply_request": str(uuid4())}
    return state


def _regenerate(args, state):
    state["mechanical_tree"] = merge.regenerate_mechanical(args.repo, state["plan"])
    return state


def _verify(args, state):
    plan = deepcopy(state["plan"])
    if plan["route"] == "mechanical":
        if "mechanical_tree" not in state:
            raise ValueError("Run forge-merge regenerate before verifying a mechanical candidate")
        worker = {}
    else:
        worker = _bound_worker(state, args.dispatch)
    if "gate" in state and "decision" not in state:
        raise ValueError("Reconciliation is awaiting the owner decision")
    if "decision" in state:
        overrides = state["decision"]["checks"]
        plan["integration_check"] = overrides.get("integration_check", plan["integration_check"])
        for change in plan["changes"]:
            change["check"] = overrides.get(change["job"], change["check"])
    prior = state.get("verification")
    if prior:
        if prior["candidate"] != args.candidate:
            raise ValueError("This reconciliation already verified a different candidate commit")
        return state
    state["verification"] = merge.verify_candidate(
        args.repo, plan, worker.get("dispatch"), agent=worker.get("agent"),
        expected_commit=args.candidate, expected_tree=state.get("mechanical_tree"),
    )
    return state


def _command(args):
    try:
        args.state = args.state.resolve()
        with file_lock(args.state):
            state = _read(args.state) if args.state.exists() else None
            if state is None and args.action != "plan":
                raise ValueError("Run forge-merge plan first")
            state = args.operation(args, state)
            atomic_write_text(args.state, json.dumps(state, indent=2) + "\n")
        print(json.dumps(state, indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


def configure_parser(parser):
    actions = parser.add_subparsers(dest="action", required=True)
    plan = _action(actions, "plan", _plan, "Save the pinned merge plan and any neutral launch intent")
    plan.add_argument("--repo", type=Path, required=True)
    plan.add_argument("--input", type=Path, required=True)
    bind = _action(actions, "bind", _bind, "Record the exact native worker identity from Orca")
    for flag in ("--run", "--task", "--dispatch", "--agent"):
        bind.add_argument(flag, required=True)
    gate = _action(actions, "gate", _gate, "Save a single owner gate request for the recorded dispatch")
    gate.add_argument("--dispatch", required=True)
    gate.add_argument("--message", required=True, help="Original Orca question message ID")
    gate.add_argument("--report", type=Path, required=True)
    decision = _action(actions, "decision", _decision, "Record the exact native owner gate and its resolution")
    decision.add_argument("--gates", type=Path, required=True, help="Full JSON receipt from Orca gate-list")
    decision.add_argument("--checks", type=Path, help="Revised checks required by the owner's decision")
    regenerate = _action(actions, "regenerate", _regenerate, "Run the documented mechanical procedure in the candidate checkout")
    regenerate.add_argument("--repo", type=Path, required=True)
    verify = _action(actions, "verify", _verify, "Verify the pinned candidate in its isolated checkout")
    verify.add_argument("--repo", type=Path, required=True)
    verify.add_argument("--candidate", required=True, help="Exact candidate commit reported by Forge")
    verify.add_argument("--dispatch", help="Exact completed reconciliation dispatch")


def _action(actions, name, operation, help_text):
    sub = actions.add_parser(name, help=help_text)
    sub.add_argument("state", type=Path, help="Path to the local reconciliation JSON state")
    sub.set_defaults(func=_command, operation=operation)
    return sub
