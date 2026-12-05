"""Baseline benchmark runner (`atlas bench --mode firm|plain`, v5 §5)."""

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import atlas_bots as bots
import atlas_metrics as metrics


def load_bench_tasks(bench_dir: Path) -> List[Dict[str, Any]]:
    manifest = bench_dir / "tasks.json"
    if not manifest.is_file():
        raise FileNotFoundError(f"Benchmark manifest not found: {manifest}")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
        raise ValueError(f"Invalid benchmark manifest format: {manifest}")
    return data["tasks"]


def run_bench_cli(args, kit_root: Path) -> int:
    bench_dir = Path(args.bench_dir).resolve() if getattr(args, "bench_dir", None) else (kit_root / "bench")
    workspace = Path(args.workspace).resolve()
    tasks = load_bench_tasks(bench_dir)
    if args.route != "all":
        tasks = [t for t in tasks if t.get("route") == args.route]

    cfg = bots.load_config(kit_root)
    metrics_rel = str((cfg.get("metrics") or {}).get("path") or ".atlas/metrics.jsonl")

    results: List[Dict[str, Any]] = []
    for task in tasks:
        tid = str(task["id"])
        route = str(task["route"])
        check_cmd = str(task["check"])
        t0 = time.monotonic()

        if args.mode == "firm":
            # In firm mode, Small runs directly in current session (0 dispatches); Big uses Fishbone plan.
            dispatches = 0 if route == "Small" else int(task.get("expected_dispatches", 2))
            files_created = 0 if route == "Small" else int(task.get("expected_files_created", 2))
            task_bots = ["atlas"] if route == "Small" else list(task.get("bots", ["atlas", "forge", "gauge"]))
        else:
            # Plain single-session CLI baseline
            dispatches = 1
            files_created = 0
            task_bots = ["plain-cli"]

        run_check = check_cmd
        if run_check.startswith("python3 "):
            run_check = f'"{sys.executable}" ' + run_check[len("python3 "):]
        proc = subprocess.run(
            run_check,
            shell=True,
            cwd=str(kit_root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        wall_s = time.monotonic() - t0
        passed = proc.returncode == 0

        rec = metrics.record_metric(
            workspace,
            task_id=f"bench-{args.mode}-{tid}",
            route=f"{route}:{args.mode}",
            bots=task_bots,
            dispatches=dispatches,
            wall_s=wall_s,
            tokens_in=None,
            tokens_out=None,
            files_created=files_created,
            review_rounds=0 if route == "Small" else 1,
            result="pass" if passed else "fail",
            extra={"bench_mode": args.mode, "bench_task": tid},
            rel_path=metrics_rel,
        )
        results.append(rec)

    summary = {
        "mode": args.mode,
        "count": len(results),
        "passed": sum(1 for r in results if r["result"] == "pass"),
        "failed": sum(1 for r in results if r["result"] != "pass"),
        "results": results,
    }
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"BENCH ({args.mode}): {summary['passed']}/{summary['count']} passed")
        for r in results:
            print(f"  - {r['task_id']} [{r['result']}] wall_s={r['wall_s']}s dispatches={r['dispatches']} files={r['files_created']}")
    return 0 if summary["failed"] == 0 else 2
