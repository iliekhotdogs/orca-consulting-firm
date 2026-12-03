# Gauge Round 2 Recheck (`qa/REVIEW-round-2.md`)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Package:** `FINAL_DELIVERABLE`
- **Round:** `2 of 4`
- **Review Scope:** `Targeted Recheck (F-01 fix)`
- **Reviewer:** Gauge (follow `/Users/wesleypang/Documents/gemini/consulting-firm/agents/03-gauge-qa-reviewer.md`)

## Instructions
1. Inspect `FINAL_DELIVERABLE/` (confirm no `__pycache__` files exist; run with `PYTHONDONTWRITEBYTECODE=1`).
2. Rerun the proof check from `F-01`: `PYTHONDONTWRITEBYTECODE=1 python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/gauge-r2.md --csv verification/evidence/gauge-r2.csv > verification/evidence/gauge-r2.stdout.txt` and verify first line is `# Hackathon Pitch Ranker` and exports match `AC-01`..`AC-04`.
3. Compute the fresh complete SHA-256 manifest using `python3 /Users/wesleypang/Documents/gemini/consulting-firm/bin/atlas digest FINAL_DELIVERABLE --base-dir /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`.
4. Write `qa/REVIEW-round-2.md` with `- **Package:** \`FINAL_DELIVERABLE\``, `- **Round:** 2 of 4`, `- **Verdict:** \`APPROVED\`` (if all criteria pass), Section 1 (Complete Bound Package Manifest table with `|<sha256>|` and `|FINAL_DELIVERABLE/...|`), Section 2 (Spec Compliance Audit by `AC-01`..`AC-04`), and Section 3 (Quality Audit).
