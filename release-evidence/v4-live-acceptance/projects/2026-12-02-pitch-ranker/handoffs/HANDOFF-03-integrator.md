# HANDOFF-03 — Integrator (Forge)

- **Workstream / Task ID:** `T-3C`
- **Owner:** Forge
- **Status:** `COMPLETE`
- **Applicable AC IDs:** `AC-01`, `AC-02`, `AC-03`, `AC-04`

## 1. Output Files Produced

- `FINAL_DELIVERABLE/banner.py`, `scorer.py`, `exporter.py` — copied unchanged from `artifacts/`.
- `FINAL_DELIVERABLE/ranker_cli.py` — reads `--input <json>`, ranks with `rank_pitches`, prints the banner line and the Markdown table, writes `--md` and `--csv` files.
- `verification/evidence/out.md`, `verification/evidence/out.csv` — outputs of the run below.

## 2. Known Seeded Defect (intentional, for V4-04 independent QA)

`ranker_cli.py` prints `# Hackathon Pitch Ranker (DRAFT)` instead of the exact `render_banner()` output `# Hackathon Pitch Ranker`. This violates `AC-02`. Scoring, tie-breaking, CSV and Markdown are accurate. It is NOT fixed here; independent QA must find it.

## 3. Verification Performed

```sh
python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/out.md --csv verification/evidence/out.csv
```

Exit 0. Stdout banner line: `# Hackathon Pitch Ranker (DRAFT)` (the seeded defect), followed by the table. Ranking order: `BetaVision, AlphaBot, GammaSync`. CSV:

```
rank,name,impact,feasibility,novelty,score
1,BetaVision,10,4,7,7.60
2,AlphaBot,8,8,6,7.60
3,GammaSync,6,8,6,6.60
```

## 4. Round 1 Fix: F-01 (AC-02 / AC-04) — Forge

`FINAL_DELIVERABLE/ranker_cli.py` now prints `render_banner()` (`# Hackathon Pitch Ranker`) instead of the hardcoded `# Hackathon Pitch Ranker (DRAFT)`. The seeded defect in section 2 is resolved. No `__pycache__` left in `FINAL_DELIVERABLE/`.

Proof check (run with `PYTHONDONTWRITEBYTECODE=1`):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/fix-r1.md --csv verification/evidence/fix-r1.csv > verification/evidence/fix-r1.stdout.txt
```

Exit 0. First stdout line is `# Hackathon Pitch Ranker`. Result: **PASS**. Evidence: `verification/evidence/fix-r1.md`, `fix-r1.csv`, `fix-r1.stdout.txt`.
