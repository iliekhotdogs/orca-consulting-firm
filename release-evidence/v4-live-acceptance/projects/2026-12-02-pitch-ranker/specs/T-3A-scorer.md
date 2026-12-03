# Task T-3A — Fix Scorer Tie-Breaking & Record Replayable Recipe PASS (Forge)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Owner:** Forge
- **Exclusive File Ownership:** `artifacts/scorer.py`, `verification/evidence/RECIPE-tiebreaker-after.txt`, `handoffs/HANDOFF-01-forge.md`
- **Applicable AC IDs:** `AC-01`, `AC-03`

## Instructions
1. Edit `artifacts/scorer.py` so `rank_pitches` orders by `(-score, -impact, -feasibility, name)` (2-decimal rounded score desc, impact desc, feasibility desc, name asc).
2. Run the exact recipe from `verification/RECIPE-tiebreaker.md` and save command, stdout (`BetaVision,AlphaBot,GammaSync`), and `PASS` verdict to `verification/evidence/RECIPE-tiebreaker-after.txt`.
3. Write `handoffs/HANDOFF-01-forge.md` with `- **Workstream / Task ID:** \`T-3A\``, `- **Status:** \`COMPLETE\``, `## 1. Output Files Produced` listing `artifacts/scorer.py` and `verification/evidence/RECIPE-tiebreaker-after.txt`, and `## 3. Verification Performed` with the exact PASS output.
