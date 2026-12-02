# Firm Correction Log (`firm-memory/correction-log.md`)

Atlas and Helm check this log before starting or coordinating work. Helm (or Atlas) appends new entries whenever a handoff, QA loop, or coordination issue reveals a reusable rule.

---

## Active Standing Rules (Learned From Real Runs)

### CL-001 — File-Based Handoffs Mandatory for Quantitative Data
- **Incident:** An early chat-based handoff dropped all four dollar amounts between upstream analysis and final brief assembly.
- **Fix:** Whenever outputs cross agents, feed integration, or carry quantitative figures/constraints, use `handoffs/HANDOFF-<id>-<bot>.md` with a `Must-Preserve Facts, Numbers & Constraints` section. Verified in pilot: file-based handoffs preserved all four dollar amounts verbatim.
- **Enforced by:** Active coordinator (`Helm` or `Atlas`) & `Gauge` (audits verbatim preservation during independent QA).

### CL-002 — Explicit Delivery Owner Required in Every Brief
- **Incident:** Pilot test deliberately omitted the delivery owner; Gauge caught the omission and verified the correction.
- **Fix:** Every `BRIEF.md` and `WORKSTREAMS.md` row MUST name an explicit single owner for each open task and deliverable.
- **Enforced by:** `Atlas` (at start/update), `Helm` (during coordination), & `Gauge` (at QA).

### CL-003 — Scale Atlas Execution vs. Delegation Proportionally (Updated in v3)
- **Incident:** In v1, Atlas frequently took over deep specialist work on multi-workstream jobs, creating a bottleneck. In v2, rigid engagement tiers over-corrected by forbidding Atlas from doing even bounded quick fixes on larger projects.
- **Fix (v3):** Atlas may perform **bounded work directly** at any point in a project (initial framing, small synthesis, routine quick fixes), but delegates to specialists whenever domain expertise, independent judgment, or parallel execution adds value—and hands multi-workstream dependencies/integration to **Helm**.
- **Enforced by:** `Atlas` and `Helm` system prompts.

### CL-004 — Version-Bound QA Approval & Post-Approval Targeted Recheck (Added in v3)
- **Incident:** Post-approval edits (for example, after a `Vex` red-team pass) risk shipping unverified changes under an older Gauge sign-off.
- **Fix (v3):** Gauge's `APPROVED` verdict applies strictly to the exact deliverable version reviewed. Any substantive edit after approval triggers a targeted Gauge recheck on the modified files and affected acceptance criteria before delivery.
- **Enforced by:** `Gauge`, `Helm`, `Vex`, and `Atlas`.

---

## Template for New Entries
```markdown
### CL-00X — <Short Rule Title>
- **Incident:** <What went wrong and in which project>
- **Fix:** <Concrete process/template/prompt change>
- **Enforced by:** <Bot responsible for checking it>
```
