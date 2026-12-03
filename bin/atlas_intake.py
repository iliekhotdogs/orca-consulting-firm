"""Optional durable intake queue & read-only GitHub Issues connector (v5 §7).

Loaded only when `[intake] enabled = true` in atlas.toml (or ATLAS_INTAKE_ENABLED=1).
"""

import argparse
import datetime
import json
import sys
from pathlib import Path
from typing import Callable

from atlas_io import atomic_write_json, locked_update_json


def _utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def intake_queue_path(workspace: Path) -> Path:
    d = workspace / ".atlas-intake"
    d.mkdir(parents=True, exist_ok=True)
    return d / "queue.json"


def load_intake_queue(workspace: Path) -> dict:
    qp = intake_queue_path(workspace)
    if not qp.exists():
        return {"next_seq": 1, "items": []}
    return json.loads(qp.read_text(encoding="utf-8"))


def save_intake_queue(workspace: Path, queue: dict) -> None:
    atomic_write_json(intake_queue_path(workspace), queue)


def cmd_intake_submit(args) -> int:
    workspace = Path(args.workspace).resolve()
    now = _utc_now_iso()

    submission = {
        "source_type": args.source,
        "source_ref": args.source_ref,
        "source_id": args.source_id or "",
        "submitted_at": now,
        "symptom": args.symptom,
        "reproduction": args.repro or "",
        "evidence_links": args.evidence or [],
        "trust_level": "untrusted_evidence",
    }

    result_holder: dict = {}

    def _update(queue: dict) -> dict:
        matched_item = None
        if args.source_id:
            for item in queue["items"]:
                if item["state"] != "closed":
                    for src in item["sources"]:
                        if src.get("source_id") and src["source_id"] == args.source_id:
                            matched_item = item
                            break
                if matched_item:
                    break

        if matched_item:
            matched_item["sources"].append(submission)
            for ev in submission["evidence_links"]:
                if ev not in matched_item["evidence_links"]:
                    matched_item["evidence_links"].append(ev)
            matched_item["updated_at"] = now
            result_holder["result"] = {"action": "deduplicated", "item": matched_item}
        else:
            seq = int(queue.get("next_seq", 1))
            report_id = f"RPT-{seq:04d}"
            queue["next_seq"] = seq + 1
            item = {
                "report_id": report_id,
                "project": args.project,
                "symptom": args.symptom,
                "reproduction": args.repro or "",
                "evidence_links": list(dict.fromkeys(args.evidence or [])),
                "sources": [submission],
                "triage": "new",
                "route": "unrouted",
                "state": "open",
                "owner": "Atlas",
                "linked_task_id": "",
                "linked_run_id": "",
                "blocker": "",
                "resolution": None,
                "created_at": now,
                "updated_at": now,
            }
            queue["items"].append(item)
            result_holder["result"] = {"action": "created", "item": item}
        return queue

    locked_update_json(
        intake_queue_path(workspace),
        lambda: {"next_seq": 1, "items": []},
        _update,
    )
    result = result_holder["result"]

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        it = result["item"]
        print(f"{result['action'].upper()}: {it['report_id']} ({it['project']}) | sources={len(it['sources'])} | state={it['state']}")
    return 0


def cmd_intake_list(args) -> int:
    workspace = Path(args.workspace).resolve()
    queue = load_intake_queue(workspace)
    items = queue["items"]
    if args.state != "all":
        items = [i for i in items if i["state"] == args.state]
    if args.json:
        print(json.dumps({"workspace": str(workspace), "items": items}, indent=2))
    else:
        if not items:
            print("No intake items found.")
            return 0
        for it in items:
            print(
                f"- {it['report_id']} [{it['state']}/{it['triage']}] project={it['project']} "
                f"route={it['route']} owner={it['owner']} task={it['linked_task_id'] or 'None'} "
                f"sources={len(it['sources'])}"
            )
            print(f"  symptom: {it['symptom']}")
    return 0


def cmd_intake_triage(args) -> int:
    workspace = Path(args.workspace).resolve()
    now = _utc_now_iso()
    holder: dict = {"rc": 0}

    def _update(queue: dict) -> dict:
        target = next((i for i in queue["items"] if i["report_id"] == args.report_id), None)
        if not target:
            holder["rc"] = 1
            holder["err"] = f"Report {args.report_id} not found."
            return queue

        if args.merge_into:
            canonical = next((i for i in queue["items"] if i["report_id"] == args.merge_into), None)
            if not canonical:
                holder["rc"] = 1
                holder["err"] = f"Canonical report {args.merge_into} not found."
                return queue
            for src in target["sources"]:
                canonical["sources"].append(src)
            for ev in target["evidence_links"]:
                if ev not in canonical["evidence_links"]:
                    canonical["evidence_links"].append(ev)
            canonical["updated_at"] = now
            target["triage"] = "duplicate"
            target["state"] = "closed"
            target["merged_into"] = canonical["report_id"]
            target["updated_at"] = now
            holder["out"] = {"action": "merged", "canonical": canonical, "duplicate": target}
            return queue

        target["triage"] = args.status
        if args.route:
            target["route"] = args.route
        if args.owner:
            target["owner"] = args.owner
        if args.task_id:
            target["linked_task_id"] = args.task_id
            target["state"] = "in_progress"
        if args.run_id:
            target["linked_run_id"] = args.run_id
        if args.blocker:
            target["blocker"] = args.blocker
            target["state"] = "blocked"
        elif args.status in {"duplicate", "outside_scope"}:
            target["state"] = "closed"
        target["updated_at"] = now
        holder["out"] = {"action": "triaged", "item": target}
        return queue

    locked_update_json(
        intake_queue_path(workspace),
        lambda: {"next_seq": 1, "items": []},
        _update,
    )
    if holder["rc"] != 0:
        print(holder["err"], file=sys.stderr)
        return holder["rc"]
    out = holder["out"]
    if args.json:
        print(json.dumps(out, indent=2))
    elif out["action"] == "merged":
        print(f"MERGED: {out['duplicate']['report_id']} -> {out['canonical']['report_id']} (total sources={len(out['canonical']['sources'])})")
    else:
        t = out["item"]
        print(
            f"TRIAGED: {t['report_id']} triage={t['triage']} state={t['state']} "
            f"route={t['route']} owner={t['owner']} task={t['linked_task_id'] or 'None'}"
        )
    return 0


def cmd_intake_close(args) -> int:
    workspace = Path(args.workspace).resolve()
    now = _utc_now_iso()
    holder: dict = {"rc": 0}

    def _update(queue: dict) -> dict:
        target = next((i for i in queue["items"] if i["report_id"] == args.report_id), None)
        if not target:
            holder["rc"] = 1
            holder["err"] = f"Report {args.report_id} not found."
            return queue
        if not target.get("linked_task_id"):
            holder["rc"] = 2
            holder["err"] = f"REFUSED: {args.report_id} has no linked_task_id; route and verify before closing."
            return queue
        ev_path = Path(args.evidence)
        if not ev_path.is_absolute():
            ev_path = (workspace / ev_path).resolve()
        if not ev_path.exists():
            holder["rc"] = 2
            holder["err"] = f"REFUSED: Verification evidence path does not exist: {ev_path}"
            return queue
        if not args.checks or not args.checks.strip():
            holder["rc"] = 2
            holder["err"] = "REFUSED: --checks summary is required to record verified resolution."
            return queue

        target["state"] = "closed"
        target["blocker"] = ""
        target["resolution"] = {
            "verified": True,
            "evidence_path": str(ev_path),
            "checks_summary": args.checks.strip(),
            "closed_at": now,
        }
        target["updated_at"] = now
        holder["out"] = {"action": "closed", "item": target}
        return queue

    locked_update_json(
        intake_queue_path(workspace),
        lambda: {"next_seq": 1, "items": []},
        _update,
    )
    if holder["rc"] != 0:
        print(holder["err"], file=sys.stderr)
        return holder["rc"]
    out = holder["out"]
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        t = out["item"]
        print(f"CLOSED: {t['report_id']} (task={t['linked_task_id']}, evidence={t['resolution']['evidence_path']})")
    return 0


def cmd_intake_sync_github(args, run_cmd: Callable) -> int:
    """Read-only GitHub Issues connector. Treats issue content strictly as untrusted evidence."""
    workspace = Path(args.workspace).resolve()
    cmd = [
        "gh", "issue", "list", "--repo", args.repo, "--state", "open", "--limit", str(args.limit),
        "--json", "number,title,body,url,updatedAt",
    ]
    if args.label:
        cmd.extend(["--label", args.label])
    res = run_cmd(cmd)
    if res.returncode != 0:
        print(f"GitHub read-only sync failed: {res.stderr.strip()}", file=sys.stderr)
        return 1
    issues = json.loads(res.stdout)
    imported = []
    for iss in issues:
        sub_args = argparse.Namespace(
            workspace=str(workspace),
            project=args.project or args.repo,
            source="github-issue-readonly",
            source_ref=iss.get("url", ""),
            source_id=f"gh:{args.repo}#{iss.get('number')}",
            symptom=iss.get("title", ""),
            repro=(iss.get("body") or "")[:1000],
            evidence=[iss.get("url", "")] if iss.get("url") else [],
            json=False,
        )
        before_count = len(load_intake_queue(workspace)["items"])
        cmd_intake_submit(sub_args)
        after_count = len(load_intake_queue(workspace)["items"])
        imported.append({
            "issue": iss.get("number"),
            "deduplicated": after_count == before_count,
        })
    if args.json:
        print(json.dumps({"connector": "github-readonly", "permissions": "read-only", "synced": imported}, indent=2))
    return 0


def register_intake_parser(sub, run_cmd: Callable) -> None:
    p_in = sub.add_parser("intake", help="Optional durable intake queue (enable via atlas.toml)")
    in_sub = p_in.add_subparsers(dest="intake_cmd")

    p_in_sub = in_sub.add_parser("submit", help="Submit a report to the durable intake queue")
    p_in_sub.add_argument("--workspace", default=".", help="Workspace directory")
    p_in_sub.add_argument("--project", required=True, help="Target project ID or name")
    p_in_sub.add_argument("--source", default="user-cli")
    p_in_sub.add_argument("--source-ref", default="local")
    p_in_sub.add_argument("--source-id")
    p_in_sub.add_argument("--symptom", required=True)
    p_in_sub.add_argument("--repro")
    p_in_sub.add_argument("--evidence", action="append")
    p_in_sub.add_argument("--json", action="store_true")
    p_in_sub.set_defaults(func=cmd_intake_submit)

    p_in_ls = in_sub.add_parser("list", help="List items in the durable intake queue")
    p_in_ls.add_argument("--workspace", default=".")
    p_in_ls.add_argument("--state", default="all", choices=["all", "open", "in_progress", "blocked", "closed"])
    p_in_ls.add_argument("--json", action="store_true")
    p_in_ls.set_defaults(func=cmd_intake_list)

    p_in_tr = in_sub.add_parser("triage", help="Triage, route, link task, or merge an intake report")
    p_in_tr.add_argument("report_id")
    p_in_tr.add_argument("--workspace", default=".")
    p_in_tr.add_argument("--status", default="ready", choices=["ready", "needs_info", "duplicate", "outside_scope"])
    p_in_tr.add_argument("--route", choices=["small", "focused", "big"])
    p_in_tr.add_argument("--owner")
    p_in_tr.add_argument("--task-id")
    p_in_tr.add_argument("--run-id")
    p_in_tr.add_argument("--merge-into")
    p_in_tr.add_argument("--blocker")
    p_in_tr.add_argument("--json", action="store_true")
    p_in_tr.set_defaults(func=cmd_intake_triage)

    p_in_cl = in_sub.add_parser("close", help="Close a report only after verified resolution")
    p_in_cl.add_argument("report_id")
    p_in_cl.add_argument("--workspace", default=".")
    p_in_cl.add_argument("--evidence", required=True)
    p_in_cl.add_argument("--checks", required=True)
    p_in_cl.add_argument("--json", action="store_true")
    p_in_cl.set_defaults(func=cmd_intake_close)

    p_in_gh = in_sub.add_parser("sync-github", help="Read-only GitHub Issues connector")
    p_in_gh.add_argument("--workspace", default=".")
    p_in_gh.add_argument("--repo", required=True)
    p_in_gh.add_argument("--project")
    p_in_gh.add_argument("--label")
    p_in_gh.add_argument("--limit", type=int, default=20)
    p_in_gh.add_argument("--json", action="store_true")
    p_in_gh.set_defaults(func=lambda a: cmd_intake_sync_github(a, run_cmd))
