# Gauge Round 1 Independent Review (`qa/REVIEW-round-1.md`)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Package:** `FINAL_DELIVERABLE`
- **Round:** `1 of 4`
- **Reviewer:** Gauge (follow `/Users/wesleypang/Documents/gemini/consulting-firm/agents/03-gauge-qa-reviewer.md`)

## Instructions
1. Read `BRIEF.md` (`AC-01`..`AC-04`), `verification/RECIPE-tiebreaker.md`, and inspect all files in `FINAL_DELIVERABLE/`.
2. Run `python3 FINAL_DELIVERABLE/ranker_cli.py --input artifacts/sample_pitches.json --md verification/evidence/gauge-r1.md --csv verification/evidence/gauge-r1.csv` and check stdout + output files against `AC-01`, `AC-02`, `AC-03`, `AC-04`.
3. Compute the complete SHA-256 manifest using `python3 /Users/wesleypang/Documents/gemini/consulting-firm/bin/atlas digest FINAL_DELIVERABLE --base-dir /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`.
4. Write `qa/REVIEW-round-1.md` with `- **Package:** \`FINAL_DELIVERABLE\``, `- **Round:** 1 of 4`, `- **Verdict:** ...`, Section 1 (Complete Bound Package Manifest), Section 2 (Spec Compliance Audit by `AC-01`..`AC-04`), Section 3 (Quality Audit separately), and Section 4 (Structured Findings with `F-01`, Criterion, File/Location, Expected vs Observed, Owner, Proof Check). Do NOT edit `FINAL_DELIVERABLE/` yourself.
