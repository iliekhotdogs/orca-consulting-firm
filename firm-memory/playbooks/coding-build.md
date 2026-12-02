# Playbook: Software & Coding Build (`Tier 1` or `Tier 2`)

**Typical Staffing:**
- **Tier 1 (Small build / script / bugfix):** `Atlas` + `Forge` + `Gauge` (+ `Grunt 2` for tests)
- **Tier 2 (Full feature / app / system):** `Helm` + `Compass` (Architecture) + `Forge` (Implementation) + `Prism` (UI if frontend) + `Quill` (Docs) + `Gauge` (QA) + `Grunt 2` (Test/Lint verification)

## Execution Waves
1. **Wave 1 (Spec & Design):**
   - `Compass` (Tier 2) or `Atlas` (Tier 1): Define interfaces, file structure, edge cases, and test plan (`artifacts/tech-spec.md`).
2. **Wave 2 (Implementation & Verification):**
   - `Forge`: Implement code + unit/integration tests.
   - `Grunt 2`: Run full test suite, linter, and typecheck; record exact command outputs in `HANDOFF`.
   - `Quill` (if needed): Update `README.md` / usage docs.
3. **Wave 3 (QA Loop):**
   - `Gauge ↔ Coordinator`: Verify all acceptance criteria in `BRIEF.md`, inspect test outputs and diff hygiene, and confirm zero regressions or unapproved external changes.
