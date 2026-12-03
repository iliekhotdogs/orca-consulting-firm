# Project Record (`BRIEF.md`)

*(Canonical durable source of project state. Read this first to resume any session; update at every meaningful transition.)*

- **Project ID:** `2026-12-02-recovery-demo`
- **Project:** Recovery & Idempotent Reconcile Demo
- **Workspace Path:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-recovery-demo`
- **Owner / Entry Point:** Atlas
- **Active Coordinator:** `Atlas`
- **Active Route:** `Big`
- **Current Workflow Mode:** `Direct (Atlas)`
- **PRD:** `None (Small route — no separate PRD required)`
- **Orca Run ID:** `run_c3c1ec587812`
- **Latest QA Approval:** `None`
- **External / Destructive Actions Permitted:** `None without explicit user approval`

---

## 1. Goal & Context
Verify fresh-session resume reuses completed sibling outputs and retries only interrupted work without duplicate dispatch.

## 2. Constraints & Must-Preserve Facts / Numbers
- Local-first; no external/destructive actions without explicit user approval

## 3. Definition of Done (Acceptance Criteria)
- [ ] `AC-01:` Produce verified summary A
- [ ] `AC-02:` Produce verified summary B

## 4. Execution Summary (Required for Big Requests)
*(Populate before dispatch on Big requests; omit or keep brief on Small requests.)*
- **Work to do:** Pending scoping (or bounded Small task)
- **Agents and ownership:** `Atlas` (owner)
- **PRD to follow:** `None (Small route — no separate PRD required)` (`AC-01`)
- **Proof of completion:** Focused verification check recorded in Section 6
- **Decisions and assumptions:** See Decisions Log below

## 5. Decisions Log
| Date | Decision | Rationale / Owner |
| :--- | :--- | :--- |
| 2026-12-02 | Initialized project record `2026-12-02-recovery-demo` (Route: `Big`) | Atlas |

## 6. Task State & Orca Tracking
| Task ID | Orca Task / Dispatch ID | Owner | Prerequisites | Inputs | Expected Output | AC IDs | Shared Files / Integrator | Check | Status | Evidence / Blocker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-1` | `direct` | `Atlas` | None | `BRIEF.md` | First useful artifact | `AC-01` | None / `Atlas` | Focused check | `IN_PROGRESS` | Pending first step |

## 7. Artifact Locations & Verification Evidence
- `BRIEF.md` — Canonical project record

## 8. Current Status & Next Action
- **Current Status:** Project initialized; ready for first useful step.
- **Blockers:** None
- **Next Useful Action:** `Atlas` to produce the first useful artifact or dispatch a specialist per the user's request.
