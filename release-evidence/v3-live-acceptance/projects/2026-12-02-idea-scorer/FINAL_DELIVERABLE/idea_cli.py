#!/usr/bin/env python3
"""Rank ideas from a .json/.csv file and print a Markdown leaderboard.

Score = 0.5*impact + 0.3*feasibility + 0.2*novelty (scorer.score, unchanged).
Usage: idea_cli.py <ideas.json|ideas.csv>
"""
import os
import sys

# shortcut: artifacts located by path relative to this file, fine while the project layout is fixed.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "artifacts"))

from formatter import render_leaderboard  # noqa: E402
from importer import load_ideas  # noqa: E402
from scorer import score  # noqa: E402


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        ideas = load_ideas(argv[0])
        for i in ideas:
            i["score"] = score(i["impact"], i["feasibility"], i["novelty"])
    except (ValueError, OSError) as e:
        print("error:", e, file=sys.stderr)
        return 2
    ideas.sort(key=lambda i: -i["score"])  # stable: ties keep input order
    print(render_leaderboard(ideas), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
