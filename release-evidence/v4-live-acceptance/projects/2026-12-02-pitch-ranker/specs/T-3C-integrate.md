# Task T-3C — Integrate FINAL_DELIVERABLE/ranker_cli.py (Integrator: Forge)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Owner / Integrator:** Forge
- **Prerequisites:** `T-3A` (`HANDOFF-01-forge.md` verified), `T-3B` (`HANDOFF-02-quill.md` verified)
- **Exclusive File Ownership:** `FINAL_DELIVERABLE/`, `handoffs/HANDOFF-03-integrator.md`
- **Applicable AC IDs:** `AC-01`, `AC-02`, `AC-03`, `AC-04`

## Instructions
1. Copy `artifacts/banner.py`, `artifacts/scorer.py`, and `artifacts/exporter.py` into `FINAL_DELIVERABLE/`.
2. Create `FINAL_DELIVERABLE/ranker_cli.py` that reads `--input <json>`, prints `render_banner()`, ranks pitches with `rank_pitches`, and writes Markdown (`--md`) and CSV (`--csv`) outputs.
3. For V4-04 independent QA testing, intentionally seed ONE defect in `FINAL_DELIVERABLE/ranker_cli.py`: print `# Hackathon Pitch Ranker (DRAFT)` instead of `render_banner()`'s exact `# Hackathon Pitch Ranker` (violating `AC-02`), while keeping scoring/tie-breaking/CSV/Markdown accurate.
4. Run `python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/out.md --csv verification/evidence/out.csv` and write `handoffs/HANDOFF-03-integrator.md` (`Status: COMPLETE`).
