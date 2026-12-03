"""Markdown and CSV exporters for ranked pitches."""

import csv
import io
from typing import Dict, List

COLUMNS = ["rank", "name", "impact", "feasibility", "novelty", "score"]


def _rows(ranked: List[Dict]) -> List[List[str]]:
    return [
        [str(i), str(p["name"]), str(p["impact"]), str(p["feasibility"]),
         str(p["novelty"]), f"{float(p['score']):.2f}"]
        for i, p in enumerate(ranked, 1)
    ]


def to_markdown(ranked: List[Dict]) -> str:
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    lines += ["| " + " | ".join(r) + " |" for r in _rows(ranked)]
    return "\n".join(lines) + "\n"


def to_csv(ranked: List[Dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(_rows(ranked))
    return buf.getvalue()
