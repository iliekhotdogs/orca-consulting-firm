# Workstreams & Execution DAG (`WORKSTREAMS.md`)

**Maintained by:** Helm (Engagement Manager — created only when workstreams have dependencies, shared outputs, or integration needs)
**Canonical Project State:** `BRIEF.md`

## Wave 1 — Parallel Foundation (Launch Simultaneously)
| ID | Owner | Task Summary | Inputs | Output Path | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `WS-1` | `<Bot>` | `<Bounded task>` | `BRIEF.md` | `artifacts/<file>` | `handoffs/HANDOFF-01-<bot>.md` | `PENDING` |
| `WS-2` | `<Bot>` | `<Bounded task>` | `BRIEF.md` | `artifacts/<file>` | `handoffs/HANDOFF-02-<bot>.md` | `PENDING` |

## Checkpoint — Mid-Project Sanity Check (Helm)
- [ ] Verify Wave 1 outputs align with `BRIEF.md` and `Constraints & Must-Preserve Facts / Numbers`
- [ ] Sync milestone status to `BRIEF.md` (and post Milestone Digest to user only if a milestone passed, a consequential decision is needed, or a blocker occurred)

## Wave 2 — Build & Integration (Depends on Wave 1)
| ID | Owner | Task Summary | Inputs | Output Path | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `WS-3` | `<Bot>` | `<Synthesis / build>` | `HANDOFF-01`, `HANDOFF-02` | `FINAL_DELIVERABLE/<file>` | `handoffs/HANDOFF-03-<bot>.md` | `BLOCKED_ON_W1` |

## Wave 3 — Independent QA & Post-Approval Recheck (`Gauge ↔ Helm`)
- **Review Round Cap:** `4` rounds (or `2` consecutive rounds on the same blocker → escalate to Atlas)
- **Red-Team Pass (`Vex`):** `Enabled` | `Not Staffed`
- **Post-Approval Edit Rule:** Any substantive edit after Gauge's `APPROVED` version requires a targeted Gauge recheck before handback to Atlas.
