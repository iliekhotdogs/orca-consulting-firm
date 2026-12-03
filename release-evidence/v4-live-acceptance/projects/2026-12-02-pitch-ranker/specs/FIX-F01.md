# Fix Gauge Finding F-01 in FINAL_DELIVERABLE/ranker_cli.py (Forge)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Finding ID:** `F-01` (from `qa/REVIEW-round-1.md`, `AC-02` / `AC-04`)
- **Owner:** Forge

## Instructions
1. Edit `FINAL_DELIVERABLE/ranker_cli.py` so it prints `render_banner()` (`# Hackathon Pitch Ranker`) instead of `# Hackathon Pitch Ranker (DRAFT)`. Do not leave `__pycache__` inside `FINAL_DELIVERABLE/` (run with `PYTHONDONTWRITEBYTECODE=1`).
2. Run the proof check: `PYTHONDONTWRITEBYTECODE=1 python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/fix-r1.md --csv verification/evidence/fix-r1.csv > verification/evidence/fix-r1.stdout.txt` and verify first line is `# Hackathon Pitch Ranker`.
3. Update `handoffs/HANDOFF-03-integrator.md` recording the `F-01` fix and proof check PASS.
