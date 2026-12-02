# Playbook: Hackathon Sprint

**Typical Staffing (Scale to Request):**
- **Concept / Scope Framing:** `Atlas` alone (or `Atlas` + `Compass`)
- **Full Sprint Build & Pitch:** `Helm` (EM) + `Compass` (Product/Arch) + `Forge` (Principal Eng) + `Prism` (UI/Demo Deck) + `Quill` (Pitch Script/README) + `Gauge` (QA) + optional `Vex` (Demo Judge Critique) + `Grunt 2` (Test/Build Checks)

## Typical Execution Flow
1. **Start (`Atlas`):** Record hackathon rules, judging rubric, deadline, and demo goal in `BRIEF.md`.
2. **Wave 1 — Rapid Architecture (`Helm` or `Atlas`):**
   - `Compass`: Define MVP scope (strictly 1 killer demo flow + cut-list), system architecture, and judging-rubric alignment (`artifacts/mvp-spec.md`).
   - `Prism`: Wireframe key screens / UI polish spec (`artifacts/ui-spec.md`).
3. **Wave 2 — Parallel Build + Pitch (`Helm`):**
   - `Forge`: Build working MVP + automated smoke tests (`FINAL_DELIVERABLE/app/`).
   - `Grunt 2`: Run build/lint/smoke checks and verify clean local startup.
   - `Quill` + `Prism`: Build 3-minute pitch script, README, and demo slides (`FINAL_DELIVERABLE/pitch-deck.*`).
4. **Wave 3 — Version-Bound QA & Optional Red-Team (`Gauge` + `Vex`):**
   - `Gauge ↔ Helm`: Verify the live demo flow works end-to-end against `mvp-spec.md` and judging criteria, with zero broken paths or mismatched claims between the pitch deck and actual code.
   - `Vex` (if staffed): Stress-test demo edge cases and technical judge Q&A. If any substantive code or deck edit is made after `Gauge` approval, run a **targeted `Gauge` recheck** before delivery.
5. **Quick Follow-Up Fixes (`Atlas`):** Post-sprint copy tweaks or minor README edits can be done directly by `Atlas` with a self-check and logged in `BRIEF.md`.
