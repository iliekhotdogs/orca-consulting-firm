# Workstreams & Execution DAG (`WORKSTREAMS.md`)

- **Maintained by:** Helm (Engagement Manager — created on Big requests when workstreams have dependencies, shared outputs, or integration work)
- **Canonical Project State:** `BRIEF.md`
- **Named Integrator:** `<Helm / Forge / Quill>`
- **Shared-File Ownership Map:** `<Explicit exclusive owner per shared file; never allow concurrent edits to the same file>`

## Wave 1 — Parallel Slices (Launch Simultaneously)
| Task ID | Owner | Prerequisites | Input Paths | Expected Output Paths | AC IDs | Completion Check | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-1A` | `<Bot>` | None | `BRIEF.md` | `artifacts/<file>` | `AC-01` | `<recipe/cmd>` | `handoffs/HANDOFF-01-<bot>.md` | `PENDING` |
| `T-1B` | `<Bot>` | None | `BRIEF.md` | `artifacts/<file>` | `AC-02` | `<recipe/cmd>` | `handoffs/HANDOFF-02-<bot>.md` | `PENDING` |

## Integration Gate (Worker Finished != Output Verified)
- [ ] Run `bin/atlas verify-handoff <project-dir> handoffs/HANDOFF-01-<bot>.md --json` → `VERIFIED`
- [ ] Run `bin/atlas verify-handoff <project-dir> handoffs/HANDOFF-02-<bot>.md --json` → `VERIFIED`
- [ ] Verify all `Must-Preserve Facts & Numbers` match `BRIEF.md`

## Wave 2 — Integration (Starts Only After Gate Passes)
| Task ID | Owner (Integrator) | Prerequisites | Input Paths | Expected Output Paths | AC IDs | Completion Check | Handoff Manifest | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-2` | `<Integrator>` | `T-1A`, `T-1B` (verified) | `HANDOFF-01`, `HANDOFF-02` | `FINAL_DELIVERABLE/<file>` | `AC-01`, `AC-02` | `<recipe/cmd>` | `handoffs/HANDOFF-03-<bot>.md` | `BLOCKED_ON_W1` |

## Wave 3 — Independent QA (`Gauge ↔ Helm`) & Optional Red-Team (`Vex`)
- **Review Round Cap:** `4` rounds (or `2` consecutive rounds with same unresolved blocker → escalate; full reviews and targeted rechecks both count)
- **Package Under Review:** `FINAL_DELIVERABLE`
- **Vex Supplement Path (Outside Package):** `qa/REDTEAM-vex.md`
- **Pre-Delivery Gate:** `bin/atlas verify-approval <project-dir> --package FINAL_DELIVERABLE` (plus `bin/atlas check-ci` when CI is configured)
