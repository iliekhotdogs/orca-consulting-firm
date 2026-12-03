# Consulting Firm Operating Manual (Orca v4 — Runnable Architecture)

This manual describes the runnable architecture of **Orca Consulting Firm v4**, wired directly to **Orca `1.4.284`** (`agent launch` + `orchestration`) and enforced by `bin/atlas` (see [`PRD.md`](PRD.md)).

---

## 1. Request Routing: Small vs Big

Atlas routes the **current request** (even inside an existing large project). Agent count alone never changes the route.

| Route | When to Choose | Workflow |
| :--- | :--- | :--- |
| **Small** | Clear outcome, bounded & reversible change, verifiable by a focused check. | Read context → execute directly or delegate 1 focused task → run check → report result & update `BRIEF.md`. Skip formal grilling, new PRD, and Helm. |
| **Big** | Unresolved consequential decisions, expensive rework, dependent deliverables, or high-stakes outcomes. | Inspect context → document-aware grilling (1 consequential question at a time with recommended answer & trade-off) → post & save 5-part **Execution Summary** with `AC-01` IDs → [Fishbone jobs](docs/fishbone.md) (Helm for coordination) → project outcome check → Gauge independent review. |

- **Mid-flight escalation:** If a Small request affects a shared contract, an approved claim, or a consequential decision, record the change in `BRIEF.md` and move remaining work to Big while preserving completed outputs.
- **Small edit on an approved package:** Still follows §5 Approval rules (targeted Gauge recheck, no Helm run required).

---

## 2. Native Orca `1.4.284` + `bin/atlas` Interfaces

| Capability | Command |
| :--- | :--- |
| **Interactive Launch (Atlas)** | `orca agent launch --environment local --agent <id> --worktree path:<dir> --prompt <text> --json` |
| **Supervised Worker Dispatch** | `orca orchestration worker-start --environment local --spec-file <path> --worktree path:<dir> --agent <id> --task-title "<title>" --json` |
| **Coordinated DAG (Helm)** | `orca orchestration run-create --environment local --objective "<goal>" --json` + `task-create --run <id> --spec-file <path> --deps '[...]' --json` |
| **Slice Verification Gate** | `atlas verify-handoff <project-dir> handoffs/HANDOFF-<id>-<bot>.md --json` |
| **Idempotent Reconciliation** | `atlas reconcile <project-dir> --json` (or `atlas status --reconcile`) |
| **Digest & Approval Verifier** | `atlas digest FINAL_DELIVERABLE --base-dir <project-dir>` + `atlas verify-approval <project-dir> --package FINAL_DELIVERABLE` |
| **Candidate-Bound CI Gate** | `atlas check-ci --ci-status-file <path> --candidate <sha>` (or `verify-approval --ci-status-file <path>`) |
| **Durable Intake Queue** | `atlas intake submit\|list\|triage\|close\|sync-github` |

---

## 3. Verifiable Slices & Idempotent Resume

- Every slice names: `Task ID`, `Owner`, `Prerequisites`, `Inputs`, `Expected Outputs`, `AC-XX` IDs, `Shared Files / Integrator`, and `Completion Check`.
- **Worker finished != output verified:** Helm/Atlas runs `atlas verify-handoff` before unblocking dependent integration tasks. A worker exiting `0` with missing outputs, `Status: BLOCKED`, or missing/failing verification evidence does **not** unblock downstream work.
- **Idempotent reconciliation (`atlas reconcile`):** Reads `BRIEF.md`, queries Orca (`worker-list` / `task-list`), verifies saved handoffs, and persists `.atlas-reconcile-state.json`. Verified outputs are reused (`REUSE_VERIFIED_OUTPUT`); interrupted tasks are retried only once settled (`RETRY_ELIGIBLE`); uncertain attempts are flagged (`UNCERTAIN_STATE`); a second reconciliation after marking a retry dispatched returns `ALREADY_SCHEDULED_NO_DUPLICATE` with zero duplicate dispatches.

---

## 4. Replayable Verification & Independent Review

- **Verification Recipes (`templates/VERIFICATION-RECIPE.md`):** Project-local recipes specifying `Setup`, `Action`, `Pass condition`, and `Evidence`. For bugs, run the exact same recipe before (baseline failure) and after (pass) the fix.
- **Gauge Review (`qa/REVIEW-round-<N>.md`):**
  - Explicit `- **Package:** \`FINAL_DELIVERABLE\`` header and full SHA-256 manifest.
  - Separate **Spec Compliance** (`AC-XX` audit) and **Quality** sections.
  - Blocking findings carry stable IDs (`F-01`, `F-02`, ...), criterion, file/line, expected vs. observed, owner, and proof check.
  - **Round caps:** 3 focused / 4 coordinated, or 2 consecutive rounds with the same unresolved blocker → `ESCALATE_CIRCUIT_BREAKER`. Full reviews and targeted rechecks both count toward the cap.

---

## 5. Enforceable Approval & CI Gate

`atlas verify-approval <project-dir> [--package FINAL_DELIVERABLE]` mechanically enforces:
1. **Complete package manifest:** Every file on disk in the target package must match Gauge's recorded SHA-256 manifest (`ADDED_UNREVIEWED`, `MISSING`, and `MODIFIED` all exit `2`).
2. **Numeric round order & package scoping:** Sorts `REVIEW-round-<N>.md` numerically (`10` > `9`), filters to the target package (separate packages do not interfere), and treats the highest-numbered round as authoritative. A newer `CHANGES_REQUIRED` or `ESCALATE_CIRCUIT_BREAKER` supersedes any older `APPROVED`.
3. **Round cap & Vex separation:** Exceeding `Round: X of Y` exits `2`. Vex supplements (`qa/REDTEAM-vex.md`) live outside `FINAL_DELIVERABLE/` unless Gauge reviews them as part of the package.
4. **CI Gate (`atlas check-ci`):** Verifies required CI checks passed on the **exact current candidate** (commit SHA or manifest digest). Pending, failed, or stale-candidate checks prevent `ready_to_merge: true`. Readiness and merge authorization remain separate decisions.

---

## 6. Durable Grok Bot–Style Intake Loop

- Queue stored at `<workspace>/.atlas-intake/queue.json` with stable `RPT-XXXX` IDs.
- Automatic deduplication on stable `source_id`; explicit cross-source grouping via `intake triage --merge-into <RPT-id>` (retaining both sources & evidence); distinct defects with similar wording stay separate.
- Task links (`linked_task_id`, `linked_run_id`) persist across restarts.
- `atlas intake close` refuses closure unless `linked_task_id` is set, the evidence file exists on disk, and passing checks are recorded.
- Optional read-only GitHub Issues connector (`atlas intake sync-github`): read-only permissions; incoming text is untrusted evidence and can never authorize actions or redefine acceptance criteria.
