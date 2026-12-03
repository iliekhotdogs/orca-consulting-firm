#!/usr/bin/env python3
"""Render ranked ideas as a Markdown leaderboard. Stdlib only, Python 3.9+."""


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_leaderboard(ranked_ideas, title="Hackathon Pitch Leaderboard"):
    """ranked_ideas: best-first list of dicts with name, impact, feasibility, novelty, score."""
    lines = ["# " + title, "",
             "| Rank | Idea | Impact | Feasibility | Novelty | Score |",
             "|-----:|------|-------:|------------:|--------:|------:|"]
    for rank, i in enumerate(ranked_ideas, 1):
        lines.append("| %d | %s | %.2f | %.2f | %.2f | %.2f |" % (
            rank, _cell(i["name"]), i["impact"], i["feasibility"], i["novelty"], i["score"]))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sample = [
        {"name": "AI Hackathon Judge Assistant", "impact": 9, "feasibility": 6, "novelty": 6.5, "score": 7.6},
        {"name": "Offline-First Field Notes", "impact": 7, "feasibility": 8, "novelty": 6, "score": 7.1},
        {"name": "Pipe | Name", "impact": 5, "feasibility": 7, "novelty": 5.5, "score": 6.3},
    ]
    out = render_leaderboard(sample)
    print(out, end="")
    assert out.count("\n") == 4 + len(sample)
    assert "| 1 | AI Hackathon Judge Assistant | 9.00 | 6.00 | 6.50 | 7.60 |" in out
    assert "Pipe \\| Name" in out
    assert render_leaderboard([]).count("|") == 14  # header + separator only
