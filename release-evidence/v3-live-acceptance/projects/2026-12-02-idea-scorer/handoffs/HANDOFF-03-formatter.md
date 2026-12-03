# HANDOFF-03 — Prism (Formatter)

## Output path
- /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v3-live-acceptance/projects/2026-12-02-idea-scorer/artifacts/formatter.py

## Signature
`render_leaderboard(ranked_ideas: list[dict], title: str = "Hackathon Idea Leaderboard") -> str`

Input: best-first list of dicts with `name`, `impact`, `feasibility`, `novelty`, `score`. Output: `# title` plus Markdown table with rank (1-based, by list order) and all numbers at 2 decimals. `|` in names is escaped. Stdlib only. Does not re-sort or recompute scores.

## Test output (`python3 artifacts/formatter.py`, exit 0, asserts pass)
```
# Hackathon Idea Leaderboard

| Rank | Idea | Impact | Feasibility | Novelty | Score |
|-----:|------|-------:|------------:|--------:|------:|
| 1 | AI Hackathon Judge Assistant | 9.00 | 6.00 | 6.50 | 7.60 |
| 2 | Offline-First Field Notes | 7.00 | 8.00 | 6.00 | 7.10 |
| 3 | Pipe \| Name | 5.00 | 7.00 | 5.50 | 6.30 |
```
