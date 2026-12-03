# Consulting Firm Operating Manual (Orca v3 — Runnable Architecture)

This manual connects Orca Consulting Firm v3’s five composable workflows (`Start`, `Resume`, `Execute`, `Coordinate`, `Review`) directly to **Orca `1.4.284`**’s native `agent launch` and `orchestration` interfaces (see [`PRD.md`](PRD.md) for full requirements).

---

## 1. Verified Orca `1.4.284` Interfaces Used

V3 uses Orca’s own runtime—no external orchestration server or custom dashboard:

| Capability | Native Orca `1.4.284` Command |
| :--- | :--- |
| **Interactive Launch (Atlas)** | `orca agent launch --environment local --agent <id> --worktree path:<dir> --prompt <text> --json` |
| **Supervised Worker Dispatch** | `orca orchestration worker-start --environment local --spec-file <path> --worktree path:<dir> --agent <id> --task-title "<title>" --json` |
| **Coordinated DAG (Helm)** | `orca orchestration run-create --environment local --objective "<goal>" --json` + `task-create --run <id> --spec-file <path> --deps '[...]' --json` + `task-list --run <id> --ready --json` |
| **Parallel Dispatch** | Launch independent `worker-start --task <id> --run <run_id>` calls concurrently, then wait for Orca wakes |
| **Inter-Agent Messaging** | `orca orchestration send --to dispatch:<id> --subject "<topic>" --body-file <path>` and `reply --id <msg_id>` |
| **Reconciliation & Recovery** | `orca orchestration worker-list --environment local --run <id> --json`, `worker-show --dispatch <id> --json`, `worker-read --dispatch <id>`, `worker-stop --dispatch <id>`, `worker-start --task <id> --retry-of <dispatch_id>` |
| **Artifact Version Binding** | `bin/atlas digest <paths>` (`sha256` digests) + `bin/atlas verify-approval <project-dir>` |

---

## 2. Five Composable Workflows

| Workflow | Owner | Trigger | Concrete Orca Behavior |
| :--- | :--- | :--- | :--- |
| **Start** | **Atlas** | New goal | Captures goal, constraints, DoD; runs `atlas init` (creates `projects/<YYYY-MM-DD>-<slug>/BRIEF.md`) when continuity is needed; takes first useful step immediately |
| **Resume** | **Atlas** | Returning in a fresh session | Reads `BRIEF.md` (and legacy v2 `STATUS.md` if present); if an Orca `run_id` is recorded, reconciles via `atlas status --reconcile` (`worker-list` / `task-list`); continues from next action without repeating intake. Asks a focused question if multiple projects match |
| **Execute** | **Atlas** or **Specialist** | Bounded work or focused specialist task | Atlas executes bounded work directly at any point (including quick fixes on larger projects). For focused specialist work, Atlas writes a task spec file and runs `orca orchestration worker-start`, recording `run_id`, `task_id`, and `dispatch_id` in `BRIEF.md` |
| **Coordinate** | **Helm** | Dependent workstreams, shared outputs, or integration | Helm creates an Orca Run (`run-create`) + Task DAG (`task-create --deps`), assigns **shared-file ownership** and a **named integrator** before dispatch (`FR-3`), dispatches independent workstreams concurrently, integrates once inputs settle, and syncs outcomes back to `BRIEF.md` |
| **Review** | **Self-check** or **Gauge** (+ optional **Vex**) | Verification before delivery | Runs available tests/builds/checks. When independent judgment matters, dispatches **Gauge** with `atlas digest` fingerprints. Gauge binds `APPROVED` to exact `sha256` digests (`FR-4`). Any post-approval edit fails `atlas verify-approval` and triggers a targeted Gauge recheck before delivery |

---

## 3. Functional Guarantees (`FR-2` through `FR-6`)

### Durable Project State & Legacy v2 Compatibility (`FR-2`)
- Every continuing project has a stable ID (`<YYYY-MM-DD>-<slug>`) and workspace path in `BRIEF.md`.
- `BRIEF.md` holds: **Goal**, **Constraints & Must-Preserve Facts**, **Acceptance Criteria**, **Decisions Log**, **Task State & Orca Tracking** (task ID, Orca run/task/dispatch ID, owner, inputs, expected output, shared files/integrator, status, evidence/blocker), **Artifact Locations & Verification Evidence**, and **Current Status & Next Action**.
- **Legacy v2 folders:** `atlas projects` and Atlas’s Resume flow read existing v2 `BRIEF.md`, `STATUS.md`, and `artifacts/` directly without requiring migration, surfacing missing fields only when they block progress.

### Delegation, Shared-File Ownership & Integration (`FR-3`)
- Every delegated task spec names: `Task ID`, `Owner`, `Inputs`, `Expected Output`, and `Completion Criteria`.
- Before parallel dispatch, the coordinator records **explicit ownership of shared files** (no two concurrent workers edit the same file in the same worktree) and **names the integrator** (typically Helm or an assigned lead) who merges outputs after dependencies settle.
- Every handoff (`handoffs/HANDOFF-<id>-<bot>.md`) points to an inspectable file/test result or explicitly states a `BLOCKER`.

### Verification, Version-Bound Approval & Targeted Recheck (`FR-4`)
- Every verification step records the exact checks run and their results.
- Gauge’s `qa/REVIEW-round-<N>.md` records `sha256` digests (from `atlas digest`) for every reviewed artifact.
- Running `atlas verify-approval <project-dir>` mechanically verifies whether on-disk deliverables still match Gauge’s latest `APPROVED` review. Any post-approval modification returns exit code `2` (`INVALIDATED`) and triggers a **targeted Gauge recheck** of the modified files and affected criteria before delivery.
- Review round limits remain enforced: **max 3 rounds** (focused QA) or **max 4 rounds** (coordinated QA), or **2 consecutive rounds** on the same blocker → `STATUS: ESCALATE_CIRCUIT_BREAKER` to Atlas.

### Failure Recovery & Orca Reconciliation (`FR-5`)
- Before relaunching interrupted work, the coordinator runs `atlas status --reconcile` (which calls `orca orchestration worker-list --environment local --run <id> --json` and `task-list`) and inspects uncertain attempts with `orca orchestration worker-show --dispatch <id>`.
- Completed outputs from finished workstreams are **preserved and reused**—never re-run unnecessarily.
- Failed/interrupted attempts are recorded in `BRIEF.md` Section 5 (including failed `dispatch_id` and reason), and only the unfinished task is retried (`orca orchestration worker-start --task <task_id> --retry-of <dispatch_id> ...`) or reassigned once its predecessor is confirmed settled.

### Consequence-Based Autonomy & Visibility (`FR-6`)
- Proceed autonomously on routine, reversible work regardless of agent count.
- Pause only for consequential decisions or external/destructive actions.
- Give the user concise status updates at milestones, blockers, or decision points, and at delivery link usable outputs, summarize verified checks, and name any remaining blockers.
