# HANDOFF-07: JSON Report

- Script: `artifacts/export_report.py` (reuses `scorer.load_json` / `scorer.compare`)
- Input: `artifacts/sample_ideas.json`
- Output: `artifacts/summary_stats.json`
- Run: `python3 artifacts/export_report.py` (succeeded)

Verified stats:
- count: 3
- top_idea: AI Hackathon Judge Assistant
- top_score: 7.6 (7.60)
- mean_score: 7.0 (7.00)

Note: JSON stores numbers as 7.6 and 7.0; numerically equal to 7.60 and 7.00.
