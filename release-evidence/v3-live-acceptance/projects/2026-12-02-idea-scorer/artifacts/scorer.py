#!/usr/bin/env python3
"""Score and compare hackathon ideas.

Weighted score = 0.5*impact + 0.3*feasibility + 0.2*novelty (each 0-10).

Usage:
  scorer.py "Name:impact,feasibility,novelty" ["Name2:..." ...]
  scorer.py --json ideas.json   (array of {name, impact, feasibility, novelty})
  scorer.py --test
"""
import json
import sys

WEIGHTS = (0.5, 0.3, 0.2)


def score(impact, feasibility, novelty):
    for v in (impact, feasibility, novelty):
        if not 0 <= v <= 10:
            raise ValueError("fields must be in 0..10, got %r" % v)
    return round(WEIGHTS[0] * impact + WEIGHTS[1] * feasibility + WEIGHTS[2] * novelty, 2)


def parse(arg):
    name, _, vals = arg.rpartition(":")
    parts = vals.split(",")
    if not name or len(parts) != 3:
        raise ValueError("bad idea %r, expected Name:impact,feasibility,novelty" % arg)
    return name.strip(), tuple(float(p) for p in parts)


def load_json(path):
    with open(path) as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("%s: expected a JSON array" % path)
    ideas = []
    for i, d in enumerate(data):
        try:
            vals = tuple(d[k] for k in ("impact", "feasibility", "novelty"))
            if not isinstance(d["name"], str) or not d["name"].strip() or not all(
                    isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
                raise TypeError
        except (KeyError, TypeError):
            raise ValueError("%s: item %d needs string name and numeric impact, feasibility, novelty" % (path, i))
        ideas.append((d["name"].strip(), tuple(float(v) for v in vals)))
    return ideas


def compare(ideas):
    """ideas: list of (name, (i, f, n)). Returns [(name, score)] best first."""
    return sorted(((n, score(*v)) for n, v in ideas), key=lambda t: -t[1])


def smoke_test():
    assert score(10, 10, 10) == 10
    assert score(8, 6, 4) == 6.6  # 4.0 + 1.8 + 0.8
    assert compare([("a", (2, 2, 2)), ("b", (9, 5, 1))])[0][0] == "b"
    assert parse("My: idea:1,2,3") == ("My: idea", (1.0, 2.0, 3.0))
    try:
        score(11, 0, 0)
        raise SystemExit("range check failed")
    except ValueError:
        pass
    print("smoke test OK")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--test":
        smoke_test()
        return 0
    try:
        if argv[0] == "--json":
            if len(argv) != 2:
                raise ValueError("--json needs exactly one path")
            ideas = load_json(argv[1])
        else:
            ideas = [parse(a) for a in argv]
        ranked = compare(ideas)
    except (ValueError, OSError) as e:
        print("error:", e, file=sys.stderr)
        return 2
    for i, (n, s) in enumerate(ranked, 1):
        print("%d. %s  %.2f" % (i, n, s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
