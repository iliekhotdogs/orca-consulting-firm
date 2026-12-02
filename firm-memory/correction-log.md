# Firm Correction Log (`firm-memory/correction-log.md`)

Atlas and Helm read this log before launching any Tier 1 or Tier 2 project. Helm appends new entries at project closeout whenever a handoff, QA loop, or coordination issue occurs.

---

## Active Standing Rules (Learned From Real Runs)

### CL-001 — File-Based Handoffs Mandatory for Quantitative Data
- **Incident:** An early chat-based handoff dropped all four dollar amounts between upstream analysis and final brief assembly.
- **Fix:** All inter-agent handoffs MUST use `handoffs/HANDOFF-<id>-<bot>.md` with a `Must-Preserve Facts, Numbers & Constraints` section. Verified in pilot: file-based handoffs preserved all four dollar amounts verbatim.
- **Enforced by:** Helm (rejects chat-only handoffs) & Gauge (audits verbatim preservation).

### CL-002 — Explicit Delivery Owner Required in Every Brief
- **Incident:** Pilot test deliberately omitted the delivery owner; Gauge caught the omission and verified the correction.
- **Fix:** Every `BRIEF.md` and `WORKSTREAMS.md` row MUST name an explicit single owner.
- **Enforced by:** Atlas (at scoping) & Gauge (at QA).

### CL-003 — Atlas Must Not Slip Into IC Execution on Multi-Step Jobs
- **Incident:** In v1, Atlas frequently did specialist work itself instead of coordinating the team, creating a single-bot bottleneck on larger jobs.
- **Fix:** Adopted the 2-tier Partner (`Atlas`) + Engagement Manager (`Helm`) model. Atlas solos *only* Tier 0 simple tasks (<10 min); on Tier 1 and Tier 2 jobs, Atlas is strictly prohibited from drafting deliverables, coding, or researching.
- **Enforced by:** Atlas system prompt & Tier triage rules.

---

## Template for New Entries
```markdown
### CL-00X — <Short Rule Title>
- **Incident:** <What went wrong and in which project>
- **Fix:** <Concrete process/template/prompt change>
- **Enforced by:** <Bot responsible for checking it>
```
