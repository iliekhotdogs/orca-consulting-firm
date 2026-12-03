# HANDOFF-02: Importer

Owner: Forge (Import Workstream), task T-2B

## Output path
`artifacts/importer.py` (Python 3.9+, stdlib only; verified on Python 3.9.6)

## Signature
```python
def load_ideas(path: str) -> list:  # list[dict]
```
- Supports `.json` (list of objects) and `.csv` (header row), chosen by file extension.
- Each returned dict: `{"name": str, "impact": float, "feasibility": float, "novelty": float}`.
- Raises `ValueError` (message names file and row) on: missing/empty `name`, missing or non-numeric score, score outside 0..10, JSON not a list of objects, unsupported extension. Missing file raises `FileNotFoundError`.
- Scores are always returned as floats (ints in input become e.g. `8.0`).

## Test
Command: `python3 artifacts/importer.py` (exit code 0)

Exact output:
```
json ok: 3 ideas
csv ok: 2 ideas
range check ok: /var/folders/zl/kllkp8nd3fz30vd6981n3y600000gn/T/tmph_zeuov3/bad.csv row 1: 'impact'=11.0 outside 0..10
ALL PASS
```
(The temp path in line 3 varies per run.)

## Notes
- Only `artifacts/importer.py` and this file were touched.
