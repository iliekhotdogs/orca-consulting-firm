# HANDOFF-01 — Forge

- **Workstream / Task ID:** `T-3A`
- **Owner:** Forge
- **Status:** `COMPLETE`
- **Applicable AC IDs:** `AC-01`, `AC-03`

## 1. Output Files Produced

- `artifacts/scorer.py` — `rank_pitches` now sorts by `(-score, -impact, -feasibility, name)` (score rounded to 2 decimals desc, impact desc, feasibility desc, name asc). Seeded tie-break bug removed.
- `verification/evidence/RECIPE-tiebreaker-after.txt` — command, stdout, and verdict of the recipe run after the fix.

## 3. Verification Performed

Ran the exact recipe from `verification/RECIPE-tiebreaker.md` from the project dir:

```sh
python3 -I -c "import json,sys; sys.path.insert(0,'artifacts'); from scorer import rank_pitches; print(','.join(p['name'] for p in rank_pitches(json.load(open('artifacts/sample_pitches.json')))))"
```

stdout:

```
BetaVision,AlphaBot,GammaSync
```

Verdict: `PASS` (stdout matches `BetaVision,AlphaBot,GammaSync` exactly; baseline was `AlphaBot,BetaVision,GammaSync` = FAIL).
