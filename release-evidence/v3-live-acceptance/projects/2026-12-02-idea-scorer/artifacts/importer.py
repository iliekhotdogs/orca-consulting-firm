"""Load idea records from .json or .csv files (stdlib only)."""
import csv
import io
import json
import os

FIELDS = ("impact", "feasibility", "novelty")


def _clean(row, where):
    name = str(row.get("name") or "").strip()
    if not name:
        raise ValueError(f"{where}: missing name")
    out = {"name": name}
    for f in FIELDS:
        try:
            v = float(row[f])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"{where}: '{f}' missing or not numeric") from None
        if not 0 <= v <= 10:  # also rejects NaN
            raise ValueError(f"{where}: '{f}'={v} outside 0..10")
        out[f] = v
    return out


def _rows(rows, label):
    return [_clean(r, f"{label} row {i}") for i, r in enumerate(rows, 1)]


def load_ideas(path: str) -> list:
    ext = os.path.splitext(path)[1].lower()
    with open(path, newline="", encoding="utf-8-sig") as fh:
        if ext == ".json":
            data = json.load(fh)
            if not isinstance(data, list) or not all(isinstance(d, dict) for d in data):
                raise ValueError(f"{path}: JSON must be a list of objects")
            return _rows(data, path)
        if ext == ".csv":
            return _rows(csv.DictReader(fh), path)
    raise ValueError(f"{path}: unsupported extension '{ext}' (use .json or .csv)")


if __name__ == "__main__":
    import tempfile

    here = os.path.dirname(os.path.abspath(__file__))
    ideas = load_ideas(os.path.join(here, "sample_ideas.json"))
    assert len(ideas) == 3 and ideas[0]["name"] == "Offline-First Field Notes", ideas
    print("json ok:", len(ideas), "ideas")

    csv_text = "name,impact,feasibility,novelty\nA,1,2,3\nB,10,0,5.5\n"
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.csv")
        with open(p, "w") as fh:
            fh.write(csv_text)
        got = load_ideas(p)
        assert got == [
            {"name": "A", "impact": 1.0, "feasibility": 2.0, "novelty": 3.0},
            {"name": "B", "impact": 10.0, "feasibility": 0.0, "novelty": 5.5},
        ], got
        print("csv ok:", len(got), "ideas")

        bad = os.path.join(d, "bad.csv")
        with open(bad, "w") as fh:
            fh.write("name,impact,feasibility,novelty\nX,11,1,1\n")
        try:
            load_ideas(bad)
            raise SystemExit("FAIL: out-of-range accepted")
        except ValueError as e:
            print("range check ok:", e)
    print("ALL PASS")
