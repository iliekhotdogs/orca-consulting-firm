# Playbook: Software & Coding Build

**Typical Staffing (Scale to Request):**
- **Quick Fix / Small Edit:** `Atlas` alone (bounded direct edit + self-check)
- **Focused Engineering Task:** `Atlas` + `Forge` (+ `Gauge` when stakes/complexity warrant, + `Grunt 2` for test/lint checks)
- **Multi-Workstream Feature / App:** `Helm` (EM) + `Compass` (Architecture) + `Forge` (Implementation) + `Prism` (UI if frontend) + `Quill` (Docs) + `Gauge` (QA) + `Grunt 2` (Test/Lint verification)

## Typical Execution Flow
1. **Start / Resume (`Atlas`):** Capture goal, technical constraints, and acceptance criteria in `BRIEF.md` (or read existing `BRIEF.md` to resume).
2. **Spec & Design (When Needed):**
   - `Atlas` (focused tasks) or `Compass` (multi-component systems): Define interfaces, file structure, edge cases, and test plan (`artifacts/tech-spec.md`).
3. **Implementation & Verification (`Forge` + optional `Grunt 2` / `Quill`):**
   - `Forge`: Implement code + unit/integration tests.
   - `Grunt 2` (optional): Run full test suite, linter, and typecheck; record exact command outputs.
   - `Quill` (if needed): Update `README.md` / usage docs.
   - Use `Helm` + `WORKSTREAMS.md` + `HANDOFF-*.md` when engineering, UI, and docs have integration dependencies.
4. **Review (`Self-Check` or `Gauge`):**
   - Routine/bounded changes: Self-check with test output and update `BRIEF.md`.
   - Higher-stakes or integrated builds: `Gauge` audits the exact deliverable version against `BRIEF.md` (max 3 rounds focused / max 4 rounds coordinated). Any substantive edit after approval triggers a **targeted `Gauge` recheck** before delivery.
