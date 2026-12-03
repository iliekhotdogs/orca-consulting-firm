# Project Record (`BRIEF.md`)

*(Canonical durable source of project state. Read this first to resume any session; update at every meaningful transition.)*

- **Project ID:** `<YYYY-MM-DD>-<slug>`
- **Project:** `<Human-Readable Name>`
- **Workspace Path:** `<absolute/path/to/projects/YYYY-MM-DD-slug>`
- **Owner / Entry Point:** Atlas
- **Active Coordinator:** `Atlas` | `Helm`
- **Active Route:** `Small` | `Big`
- **Current Workflow Mode:** `Direct (Atlas)` | `Focused Specialist` | `Coordinated (Helm)` | `Review` | `Complete`
- **PRD:** `<path/to/PRD.md or None (Small route)>`
- **Orca Run ID:** `None` | `run_<id>`
- **Latest QA Approval:** `None (self-checked)` | `APPROVED vX.Y (qa/REVIEW-round-<N>.md)`
- **External / Destructive Actions Permitted:** `None without explicit user approval`

---

## 1. Goal & Context
`<2-4 sentences stating the user's goal, audience, and why it matters.>`

## 2. Constraints & Must-Preserve Facts / Numbers
- `<Exact constraint, budget, deadline, or figure that must not be dropped or mutated>`

## 3. Definition of Done (Acceptance Criteria)
*(Use stable observable IDs `AC-01`, `AC-02`, ... and carry them into `WORKSTREAMS.md`, `HANDOFF-*.md`, and `qa/REVIEW-round-*.md`.)*
- [ ] `AC-01:` `<Exact observable verifiable requirement>`
- [ ] `AC-02:` `<Exact observable verifiable requirement>`
- [ ] `AC-03:` `<Exact observable verifiable requirement>`

## 4. Execution Summary (Required Before Dispatch on Big Requests)
- **Work to do:** `<Ordered deliverables and explicit exclusions>`
- **Agents and ownership:** `<Agents used, what each owns, integrator, and reviewer>`
- **PRD to follow:** `<Path to PRD and applicable AC-01..AC-NN IDs>`
- **Proof of completion:** `<Verification recipes/checks, expected results, and evidence locations>`
- **Decisions and assumptions:** `<Resolved decisions, reversible assumptions, and anything awaiting authorization>`

## 5. Decisions Log
| Date | Decision | Rationale / Owner |
| :--- | :--- | :--- |
| `<YYYY-MM-DD>` | `<Key scope, architecture, or trade-off decision>` | `<User / Atlas / Helm>` |

## 6. Task State & Orca Tracking
*(For parallel work, assign exclusive shared-file ownership and name the integrator before dispatch. Record failed/interrupted attempts for idempotent recovery.)*

| Task ID | Orca Task / Dispatch ID | Owner | Prerequisites | Inputs | Expected Output | AC IDs | Shared Files / Integrator | Check | Status | Evidence / Blocker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-1` | `direct` or `task_... / ctx_...` | `Atlas` | None | `BRIEF.md` | `artifacts/<file>` | `AC-01` | None / `Atlas` | `<recipe/cmd>` | `DONE` | `<file path or test output>` |

## 7. Artifact Locations & Verification Evidence
- `artifacts/<file>` — `<description>`
- `verification/RECIPE-<name>.md` — `<replayable verification recipe>`
- `FINAL_DELIVERABLE/<file>` — `<description>`
- **Checks Run:** `<command + pass/fail summary>`

## 8. Current Status & Next Action
- **Current Status:** `<1-2 sentences on completed work and current state>`
- **Blockers:** `None` *(or exact blocker + owner)*
- **Next Useful Action:** `<Exact next step + responsible owner so any fresh session can resume immediately>`
