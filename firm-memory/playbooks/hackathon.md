# Playbook: Hackathon Sprint (`Tier 2`)

**Typical Staffing:** `Helm` (EM) + `Compass` (Product/Arch) + `Forge` (Principal Eng) + `Prism` (UI/Demo Deck) + `Quill` (Pitch Script/README) + `Gauge` (QA) + `Vex` (Optional Demo Judge Critique) + `Grunt 2` (Test/Build Checks).

## Execution Waves
1. **Wave 1 (Rapid Architecture — Timeboxed):**
   - `Compass`: Define MVP scope (strictly 1 killer demo flow + cut-list), system architecture, and judging-rubric alignment (`artifacts/mvp-spec.md`).
   - `Prism`: Wireframe key screens / UI polish spec (`artifacts/ui-spec.md`).
2. **Wave 2 (Parallel Build + Pitch):**
   - `Forge`: Build working MVP + automated smoke tests (`FINAL_DELIVERABLE/app/`).
   - `Grunt 2`: Run build/lint/smoke checks and verify clean local startup.
   - `Quill` + `Prism`: Build 3-minute pitch script, README, and demo slides (`FINAL_DELIVERABLE/pitch-deck.*`).
3. **Wave 3 (QA Loop):**
   - `Gauge ↔ Helm`: Verify the live demo flow works end-to-end against `mvp-spec.md` and judging criteria, with zero broken paths or mismatched claims between the pitch deck and actual code.
   - `Vex` (if staffed): Stress-test demo edge cases and technical judge Q&A.
