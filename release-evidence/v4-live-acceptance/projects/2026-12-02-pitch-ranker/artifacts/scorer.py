"""Weighted pitch scorer."""

from typing import Dict, List


def score_pitch(pitch: Dict) -> float:
    return round(
        0.5 * float(pitch["impact"])
        + 0.3 * float(pitch["feasibility"])
        + 0.2 * float(pitch["novelty"]),
        2,
    )


def rank_pitches(pitches: List[Dict]) -> List[Dict]:
    enriched = []
    for p in pitches:
        item = dict(p)
        item["score"] = score_pitch(p)
        enriched.append(item)
    enriched.sort(key=lambda x: (-x["score"], -float(x["impact"]), -float(x["feasibility"]), x["name"]))
    return enriched
