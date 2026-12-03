# Task T-3B — Build Markdown & CSV Exporter (Quill)
- **Project Dir:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Owner:** Quill
- **Exclusive File Ownership:** `artifacts/exporter.py`, `handoffs/HANDOFF-02-quill.md`
- **Applicable AC IDs:** `AC-04`

## Instructions
1. Create `artifacts/exporter.py` with `to_markdown(ranked)` and `to_csv(ranked)` functions (stdlib only). Both must include columns `rank,name,impact,feasibility,novelty,score` with 1-based distinct ranks `1..N` and 2-decimal scores (e.g., `7.60`).
2. Verify `artifacts/exporter.py` via `python3 -m py_compile artifacts/exporter.py` and a quick inline smoke check.
3. Write `handoffs/HANDOFF-02-quill.md` with `- **Workstream / Task ID:** \`T-3B\``, `- **Status:** \`COMPLETE\``, `## 1. Output Files Produced` listing `artifacts/exporter.py`, and `## 3. Verification Performed` with the exact PASS output.
