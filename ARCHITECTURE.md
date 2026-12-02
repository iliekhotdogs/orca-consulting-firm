# Consulting Firm Operating Manual (Orca v3)

This manual defines the **composable v3 operating model** for the Orca Consulting Firm (see [`PRD.md`](PRD.md) for the full product specification). **Atlas** is the single entry point for every project, scaling execution, coordination, approval, and review proportionally to the current request—so one project can move smoothly between a quick fix, a focused specialist task, and a multi-workstream build without losing context.

---

## 1. Five Composable Workflows

Instead of rigid engagement tiers, every request on a project uses whichever combination of these five capabilities fits the current step:

| Capability | Owner | When It Runs | Artifacts Used |
| :--- | :--- | :--- | :--- |
| **1. Start** | **Atlas** | New goal arrives | Creates lightweight `BRIEF.md` (for any work needing continuity) and takes the first useful step immediately |
| **2. Resume** | **Atlas** | Returning to an existing project in a new session | Reads `BRIEF.md` (goal, constraints, decisions, status, next action) and continues without repeating intake |
| **3. Execute** | **Atlas** or **Specialists** | Doing the actual work | Atlas executes bounded work directly at any point; brings in specialists/Grunts when expertise, independent judgment, or parallel execution adds value |
| **4. Coordinate** | **Helm** | Workstreams have dependencies, shared outputs, or integration needs | `WORKSTREAMS.md`, `handoffs/HANDOFF-*.md`, and optional `STATUS.md`; syncs outcomes back to `BRIEF.md` |
| **5. Review** | **Self-check** or **Gauge** (+ optional **Vex**) | Verifying outputs before delivery | Self-check for routine/bounded work; **Gauge** for independent review (`qa/REVIEW-round-<N>.md`) with version-bound approval and targeted recheck after post-approval edits |

---

## 2. How a Project Evolves Over Its Lifetime

```mermaid
flowchart TD
    U["User Request"] --> A["Atlas (Single Entry Point)"]
    A --> Q{"Existing Project?"}
    Q -- "No (Start)" --> S["Create BRIEF.md (if continuity needed)"]
    Q -- "Yes (Resume)" --> R["Read BRIEF.md (state, decisions, next action)"]
    S --> M{"Scale Workflow to Current Request"}
    R --> M

    M -- "Bounded direct work" --> D["Atlas Executes Directly + Self-Check"]
    M -- "Focused specialist task" --> SP["Atlas dispatches Specialist(s)"]
    M -- "Dependent / integrated workstreams" --> H["Helm Coordinates (WORKSTREAMS.md + HANDOFFs)"]

    D --> UP["Update BRIEF.md & Deliver"]
    SP --> RV{"Independent QA Warranted?"}
    H --> RV

    RV -- "No (Routine)" --> UP
    RV -- "Yes" --> G["Gauge Audits Deliverable Version (vX.Y)"]
    G -- "CHANGES_REQUIRED (< Cap)" --> FIX["Coordinator routes fixes to Owners"]
    FIX --> G
    G -- "Circuit-Breaker Hit" --> ESC["Escalate to Atlas / User"]
    G -- "APPROVED (vX.Y)" --> VX{"Vex Red-Team Staffed?"}
    VX -- "No" --> UP
    VX -- "Yes" --> VT["Vex Challenge Pass"]
    VT -- "PASS_WITH_NOTES (No substantive edits)" --> UP
    VT -- "Substantive Edit Made (vX.Y+1)" --> TR["Gauge Targeted Recheck on Affected Criteria"]
    TR -- "APPROVED (vX.Y+1)" --> UP
```

---

## 3. Core Operating Rules

### A. One Durable Source of Project State (`BRIEF.md`)
- Every project that needs continuity has **one canonical state file**: `projects/<YYYY-MM-DD>-<slug>/BRIEF.md`.
- `BRIEF.md` stores: **Goal & Context**, **Constraints & Must-Preserve Facts/Numbers**, **Definition of Done**, **Decisions Log**, **Current Status & Next Action** (active owner, current mode, open tasks, latest QA-approved version), and (when applicable) **Active Staffing & Deliverable Paths**.
- Any session can resume cleanly by reading `BRIEF.md` first—never repeating intake.
- When Helm is active, Helm may maintain `STATUS.md` for live multi-workstream tracking, and always syncs milestones, decisions, and next actions back to `BRIEF.md`.

### B. Consequence-Based Approval Gates (Never Agent-Count-Based)
- **Proceed autonomously** on routine, reversible work—whether 1 agent or 6 agents are involved.
- **Pause for user input only when:**
  1. A **consequential decision** is needed (e.g., major scope/direction pivot, ambiguous strategic trade-off, or significant time/cost commitment), OR
  2. An **external or destructive action** requires authorization (deploying, pushing to external repos, sending external communications, modifying production systems, or deleting user data).
- **Agent count alone never triggers an approval pause.**

### C. Proportional Handoffs & Coordination
- **Atlas** may perform bounded direct work at any stage of a project (initial framing, small synthesis, or a later quick fix) without restarting coordination.
- Bring in **specialists** when domain depth, independent judgment, or parallel execution adds value—avoiding letting Atlas become a bottleneck on deep specialist work.
- Bring in **Helm** when workstreams have **dependencies, shared outputs, or integration requirements**.
- Use `WORKSTREAMS.md` and `handoffs/HANDOFF-*.md` whenever they help agents or humans pick up, coordinate, or verify work—and **always** when quantitative figures, dollar amounts, or multi-agent dependencies must be preserved (`CL-001`).

### D. Version-Bound Review & Post-Approval Targeted Recheck
- **Routine / bounded work:** Self-check against `BRIEF.md` and constraints.
- **Independent review (`Gauge`):** Used whenever stakes, complexity, or multi-workstream integration warrant independent verification.
- **Version-Bound Approval:** Gauge's `STATUS: APPROVED` applies **only to the exact deliverable version reviewed** (recorded by version label, file list, and timestamp/commit in `qa/REVIEW-round-<N>.md` and `BRIEF.md`).
- **Targeted Recheck Rule:** If **Vex** or any other agent makes a **substantive edit** after Gauge approval (altering numbers, logic, claims, code behavior, or structure), the coordinator MUST run a **targeted Gauge recheck** on the modified files and affected acceptance criteria before delivery.
- **Review Limits & Escalation (Circuit-Breaker):**
  - Max **3 rounds** for focused/single-workstream QA; max **4 rounds** for coordinated multi-workstream QA.
  - Or **2 consecutive rounds** with the same unresolved blocker.
  - When tripped, Gauge sets `STATUS: ESCALATE_CIRCUIT_BREAKER` and the coordinator escalates a compact decision packet to Atlas / the user.

---

## 4. Standard Project Workspace Layout

Folders and files are created **only as needed**—a solo start only needs `BRIEF.md` and its first artifact:

```text
projects/<YYYY-MM-DD>-<project-slug>/
├── BRIEF.md                 # Single durable source of project state (required for continuity)
├── artifacts/               # Working files, prototypes, research, models, drafts
├── WORKSTREAMS.md           # Added when Helm coordinates dependent workstreams
├── STATUS.md                # Optional live coordination digest while Helm is active
├── handoffs/                # Added when multi-agent / quantitative handoffs need preservation
│   └── HANDOFF-01-<bot>.md
├── qa/                      # Added when Gauge or Vex reviews deliverables
│   ├── REVIEW-round-1.md    # Version-bound QA report (full or targeted recheck)
│   └── REDTEAM-vex.md       # Optional Vex challenge report
└── FINAL_DELIVERABLE/       # Client-ready outputs handed to the user
```

---

## 5. Evolution From v2 to v3

| Area | v2 (Fixed Tiers) | v3 (Composable Workflows) |
| :--- | :--- | :--- |
| **Workflow Selection** | Fixed `Tier 0 / Tier 1 / Tier 2` with overlap at 3 bots | Five composable capabilities (`Start`, `Resume`, `Execute`, `Coordinate`, `Review`) scaled to the current request |
| **Atlas Execution** | Forbidden from doing any IC work on Tier 1/2 projects | Can do bounded work directly at any point; delegates when expertise, independence, or parallelism adds value |
| **Project State** | Split across `BRIEF.md` and `STATUS.md` | Single durable source of truth in `BRIEF.md` for seamless cross-session resume |
| **Approval Gates** | Coupled to Tier 2 / agent count | Strictly consequence-based (consequential decisions or external/destructive actions only) |
| **Post-Approval Edits** | Informal re-verify note | Explicit **version-bound** Gauge approval; any post-approval substantive edit triggers a **targeted recheck** |
