"""Hackathon Pitch Ranker CLI."""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from banner import render_banner  # noqa: E402
from exporter import to_csv, to_markdown  # noqa: E402
from scorer import rank_pitches  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--md")
    ap.add_argument("--csv")
    args = ap.parse_args()

    with open(args.input) as f:
        ranked = rank_pitches(json.load(f))

    print(render_banner())
    print(to_markdown(ranked), end="")

    for path, text in ((args.md, to_markdown(ranked)), (args.csv, to_csv(ranked))):
        if path:
            with open(path, "w") as f:
                f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
