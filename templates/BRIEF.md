# Project Record (`BRIEF.md`)

*(Canonical durable source of project state. Read this first to resume any session; update at every meaningful transition.)*

- **Project ID:** `<YYYY-MM-DD>-<slug>`
- **Project:** `<Human-Readable Name>`
- **Workspace Path:** `<absolute/path/to/projects/YYYY-MM-DD-slug>`
- **Owner / Entry Point:** Atlas
- **Active Coordinator:** `Atlas` | `Helm`
- **Current Workflow Mode:** `Direct (Atlas)` | `Focused Specialist` | `Coordinated (Helm)` | `Review` | `Complete`
- **Orca Run ID:** `None` | `run_<id>`
- **Latest QA Approval:** `None (self-checked)` | `APPROVED vX.Y (qa/REVIEW-round-<N>.md)`
- **External / Destructive Actions Permitted:** `None without explicit user approval`

---

## 1. Goal & Context
`<2-4 sentences stating the user's goal, audience, and why it matters.>`

## 2. Constraints & Must-Preserve Facts / Numbers
- `<Exact constraint, budget, deadline, or figure that must not be dropped or mutated>`

## 3. Definition of Done (Acceptance Criteria)
- [ ] `AC-1:` `<Exact verifiable requirement>`
- [ ] `AC-2:` `<Exact verifiable requirement>`
- [ ] `AC-3:` `<Exact verifiable requirement>`

## 4. Decisions Log
| Date | Decision | Rationale / Owner |
| :--- | :--- | :--- |
| `<YYYY-MM-DD>` | `<Key scope, architecture, or trade-off decision>` | `<User / Atlas / Helm>` |

## 5. Task State & Orca Tracking
*(Record Orca task/dispatch IDs when delegated. For parallel work, assign shared-file ownership and name the integrator before dispatch. Record failed/interrupted attempts here for recovery.)*

| Task ID | Orca Task / Dispatch ID | Owner | Inputs | Expected Output | Shared Files / Integrator | Status | Evidence / Blocker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-1` | `direct` or `task_... / disp_...` | `Atlas` | `BRIEF.md` | `artifacts/<file>` | None / `Atlas` | `DONE` | `<file path or test output>` |

## 6. Artifact Locations & Verification Evidence
- `artifacts/<file>` — `<description>`
- `FINAL_DELIVERABLE/<file>` — `<description>`
- **Checks Run:** `<command + pass/fail summary>`

## 7. Current Status & Next Action
- **Current Status:** `<1-2 sentences on completed work and current state>`
- **Blockers:** `None` *(or exact blocker + owner)*
- **Next Useful Action:** `<Exact next step + responsible owner so any fresh session can resume immediately>`
