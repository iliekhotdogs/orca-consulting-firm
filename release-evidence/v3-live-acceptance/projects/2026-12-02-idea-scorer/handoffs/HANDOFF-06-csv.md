# HANDOFF-06: CSV Export

- Script: `artifacts/export_csv.py`
- Input: `artifacts/sample_ideas.json`
- Output: `artifacts/ranked_export.csv`
- Formula: `0.5*impact + 0.3*feasibility + 0.2*novelty` (rounded to 2 decimals), sorted descending
- Rows: 3 data rows (plus 1 header)
- Run: `python3 artifacts/export_csv.py` (succeeded)
