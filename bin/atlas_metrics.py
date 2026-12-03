"""Metrics logging and summary statistics (v5 §5)."""

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

from atlas_io import append_jsonl


def metrics_path(workspace: Path, rel_path: str = ".atlas/metrics.jsonl") -> Path:
    return workspace / rel_path


def record_metric(
    workspace: Path,
    *,
    task_id: str,
    route: str,
    bots: List[str],
    dispatches: int,
    wall_s: float,
    tokens_in: Optional[int] = None,
    tokens_out: Optional[int] = None,
    files_created: int = 0,
    review_rounds: int = 0,
    result: str = "ok",
    extra: Optional[Dict[str, Any]] = None,
    rel_path: str = ".atlas/metrics.jsonl",
) -> Dict[str, Any]:
    """Append one metric record to <workspace>/.atlas/metrics.jsonl.

    Token counts MUST come from Orca worker output when provided, else None (never estimated).
    """
    entry: Dict[str, Any] = {
        "task_id": task_id,
        "route": route,
        "bots": list(bots),
        "dispatches": int(dispatches),
        "wall_s": round(float(wall_s), 3),
        "tokens_in": int(tokens_in) if tokens_in is not None else None,
        "tokens_out": int(tokens_out) if tokens_out is not None else None,
        "files_created": int(files_created),
        "review_rounds": int(review_rounds),
        "result": result,
    }
    if extra:
        entry.update(extra)
    append_jsonl(metrics_path(workspace, rel_path), entry)
    return entry


def _percentile(values: List[float], pct: float) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    k = (len(ordered) - 1) * (pct / 100.0)
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (k - lo)


def summarize_metrics(workspace: Path, rel_path: str = ".atlas/metrics.jsonl") -> Dict[str, Any]:
    path = metrics_path(workspace, rel_path)
    records: List[Dict[str, Any]] = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    by_route: Dict[str, List[Dict[str, Any]]] = {}
    for rec in records:
        route = str(rec.get("route") or "unknown")
        by_route.setdefault(route, []).append(rec)

    summary: Dict[str, Any] = {}
    for route, items in sorted(by_route.items()):
        walls = [float(r["wall_s"]) for r in items if isinstance(r.get("wall_s"), (int, float))]
        dispatches = [float(r["dispatches"]) for r in items if isinstance(r.get("dispatches"), (int, float))]
        files = [float(r["files_created"]) for r in items if isinstance(r.get("files_created"), (int, float))]
        summary[route] = {
            "count": len(items),
            "wall_s_median": round(_percentile(walls, 50) or 0.0, 3),
            "wall_s_p90": round(_percentile(walls, 90) or 0.0, 3),
            "dispatches_median": round(_percentile(dispatches, 50) or 0.0, 2),
            "dispatches_p90": round(_percentile(dispatches, 90) or 0.0, 2),
            "files_created_median": round(_percentile(files, 50) or 0.0, 2),
            "files_created_p90": round(_percentile(files, 90) or 0.0, 2),
        }
    return {"path": str(path), "total": len(records), "by_route": summary}
