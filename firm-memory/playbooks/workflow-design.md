# Playbook: Workflow & Systems Design (`Tier 1` or `Tier 2`)

**Typical Staffing:** `Helm` (EM, if Tier 2) + `Compass` (Workflow Architect) + `Forge` (Automation/Prototyping) + `Quill` (SOPs/Runbooks) + `Prism` (Process Diagrams) + `Relay` (Tool/Ops Glue) + `Gauge` (QA).

## Execution Waves
1. **Wave 1 (Audit & Design):**
   - `Compass`: Map current-state bottlenecks, failure modes, and target-state workflow with clear ownership, gates, and fallback rules (`artifacts/workflow-design.md`).
   - `Relay`: Audit tool integrations, config schemas, or operational edge cases (`artifacts/ops-audit.md`).
2. **Wave 2 (Artifacts & Automation):**
   - `Prism`: Produce clean Mermaid/visual architecture diagrams.
   - `Forge`: Build any helper scripts, templates, or config files.
   - `Quill`: Write clear, actionable SOPs and operating manuals (`FINAL_DELIVERABLE/`).
3. **Wave 3 (QA Loop):**
   - `Gauge ↔ Coordinator`: Dry-run the workflow end-to-end against a realistic test scenario (and a failure/blocker scenario) to verify there are no dead ends, circular dependencies, or unowned handoffs.
