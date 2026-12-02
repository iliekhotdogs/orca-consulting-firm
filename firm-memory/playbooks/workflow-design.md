# Playbook: Workflow & Systems Design

**Typical Staffing (Scale to Request):**
- **Initial Audit / Framing:** `Atlas` alone (or `Atlas` + `Compass`)
- **Full Workflow Redesign & Implementation:** `Helm` (EM) + `Compass` (Workflow Architect) + `Forge` (Automation/Prototyping) + `Quill` (SOPs/Runbooks) + `Prism` (Process Diagrams) + `Relay` (Tool/Ops Glue) + `Gauge` (QA)

## Typical Execution Flow
1. **Start / Resume (`Atlas`):** Capture current pain points, constraints, and target outcomes in `BRIEF.md`.
2. **Wave 1 — Audit & Design:**
   - `Compass`: Map current-state bottlenecks, failure modes, and target-state workflow with clear ownership, gates, and fallback rules (`artifacts/workflow-design.md`).
   - `Relay`: Audit tool integrations, config schemas, or operational edge cases (`artifacts/ops-audit.md`).
3. **Wave 2 — Artifacts & Automation (`Helm` coordinates if multi-workstream):**
   - `Prism`: Produce clean Mermaid/visual architecture diagrams.
   - `Forge`: Build helper scripts, templates, or config files.
   - `Quill`: Write clear, actionable SOPs and operating manuals (`FINAL_DELIVERABLE/`).
4. **Wave 3 — Version-Bound QA (`Gauge`):**
   - `Gauge ↔ Coordinator`: Dry-run the workflow end-to-end against a realistic test scenario (and a failure/blocker scenario) to verify there are no dead ends, circular dependencies, or unowned handoffs. Any substantive post-approval edit triggers a **targeted `Gauge` recheck** before delivery.
