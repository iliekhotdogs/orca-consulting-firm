# Playbook: Case Competition (`Tier 2`)

**Typical Staffing:** `Helm` (EM) + `Compass` (Strategy) + `Scout` (Research) + `Ledger` (Financials) + `Quill` (Narrative/Memo) + `Prism` (Slide Deck) + `Gauge` (QA) + `Vex` (Judge Red-Team) + `Grunt 1` (Case PDF extraction) + `Grunt 3` (Source checks).

## Execution Waves
1. **Wave 1 (Parallel Foundation):**
   - `Grunt 1`: Extract every exhibit, table, dollar amount, and constraint from the case prompt into `artifacts/case-facts.md`.
   - `Scout`: External market/competitor benchmarks (`artifacts/market-research.md`).
   - `Compass`: Build MECE issue tree and 3 strategic options with trade-offs (`artifacts/strategy-options.md`).
2. **Mid-Project Sanity Check (`Helm`):**
   - Lock the winning recommendation and verify all case prompt constraints are respected.
3. **Wave 2 (Quant + Synthesis):**
   - `Ledger`: Build financial impact model (ROI, payback, sensitivity table) in `artifacts/financial-model.md`.
   - `Quill`: Draft executive memo + slide-by-slide storyline (`artifacts/storyline.md`).
   - `Prism`: Produce final consulting slide deck (`FINAL_DELIVERABLE/deck.*`) with action titles and visual charts.
4. **Wave 3 (QA Loop + Judge Prep):**
   - `Gauge ↔ Helm`: Audit every number across `case-facts.md`, `financial-model.md`, and `FINAL_DELIVERABLE/` until `APPROVED`.
   - `Vex`: Produce `FINAL_DELIVERABLE/judge-qa-prep.md` (top 5 hardest judge attacks + crisp rebuttals).
