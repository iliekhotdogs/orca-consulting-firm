# Workstreams & Execution DAG (`WORKSTREAMS.md`)

**Maintained by:** Helm (Engagement Manager)

## Wave 1 — Parallel Foundation (Launch Simultaneously)
| ID | Owner | Task Summary | Inputs | Output Path | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `WS-1` | `<Bot>` | `<Bounded task>` | `BRIEF.md` | `artifacts/<file>` | `handoffs/HANDOFF-01-<bot>.md` | `PENDING` |
| `WS-2` | `<Bot>` | `<Bounded task>` | `BRIEF.md` | `artifacts/<file>` | `handoffs/HANDOFF-02-<bot>.md` | `PENDING` |

## Checkpoint — Mid-Project Sanity Check (Helm)
- [ ] Verify Wave 1 outputs align with `BRIEF.md` and `Must-Preserve Facts & Numbers`
- [ ] Post Milestone Digest to user if milestone hit, decision needed, or blocker found

## Wave 2 — Build & Synthesis (Depends on Wave 1)
| ID | Owner | Task Summary | Inputs | Output Path | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `WS-3` | `<Bot>` | `<Synthesis / build>` | `HANDOFF-01`, `HANDOFF-02` | `FINAL_DELIVERABLE/<file>` | `handoffs/HANDOFF-03-<bot>.md` | `BLOCKED_ON_W1` |

## Wave 3 — Reviewer-Gated Completion Loop (`Gauge ↔ Helm`)
- **Max Rounds:** `4` (Tier 2) / `3` (Tier 1)
- **Red-Team Pass (`Vex`):** `Enabled` | `Not Staffed`
