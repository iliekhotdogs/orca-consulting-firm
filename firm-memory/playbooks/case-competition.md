# Playbook: Case Competition

**Typical Staffing (Scale to Request):**
- **Initial Framing:** `Atlas` alone (creates `BRIEF.md` + problem frame)
- **Full Multi-Workstream Pitch:** `Helm` (EM) + `Compass` (Strategy) + `Scout` (Research) + `Ledger` (Financials) + `Quill` (Narrative/Memo) + `Prism` (Slide Deck) + `Gauge` (QA) + `Vex` (Judge Red-Team) + `Grunt 1` (Case PDF extraction) + `Grunt 3` (Source checks)

## Typical Execution Flow
1. **Start (`Atlas`):** Capture prompt constraints, rubric weights, and must-preserve numbers in `BRIEF.md`. Produce an initial framing or hand directly to `Helm` when multiple dependent workstreams are ready.
2. **Wave 1 — Parallel Foundation (`Helm`):**
   - `Grunt 1`: Extract every exhibit, table, dollar amount, and constraint from the case prompt into `artifacts/case-facts.md` + `HANDOFF`.
   - `Scout`: External market/competitor benchmarks (`artifacts/market-research.md` + `HANDOFF`).
   - `Compass`: Build MECE issue tree and 3 strategic options with trade-offs (`artifacts/strategy-options.md`).
3. **Mid-Project Sanity Check (`Helm`):**
   - Lock the winning recommendation (pausing for user input only if there is a consequential strategic trade-off) and sync decisions to `BRIEF.md`.
4. **Wave 2 — Quant + Synthesis (`Helm`):**
   - `Ledger`: Build financial impact model (ROI, payback, sensitivity table) in `artifacts/financial-model.md` + `HANDOFF`.
   - `Quill`: Draft executive memo + slide-by-slide storyline (`artifacts/storyline.md`).
   - `Prism`: Produce final consulting slide deck (`FINAL_DELIVERABLE/deck.*`) with action titles and visual charts.
5. **Wave 3 — Version-Bound QA & Judge Red-Team (`Gauge` + `Vex`):**
   - `Gauge ↔ Helm`: Audit every number across `case-facts.md`, `financial-model.md`, and `FINAL_DELIVERABLE/` until `APPROVED` for `v1.0` (max 4 rounds).
   - `Vex`: Produce `FINAL_DELIVERABLE/judge-qa-prep.md` (top 5 hardest judge attacks + crisp rebuttals). If `Vex` triggers any substantive edit (`v1.1`), run a **targeted `Gauge` recheck** on the affected criteria before `Atlas` delivers.
