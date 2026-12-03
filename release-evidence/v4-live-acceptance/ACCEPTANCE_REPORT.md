# Orca Consulting Firm v4 — Live Acceptance Report

- **Date:** 2026-12-02
- **Reference v3 Commit:** `e7f1cc5` (historical v3 acceptance report in `release-evidence/v3-live-acceptance/` preserved untouched and re-verified readable by v4 `verify-approval`)
- **Runtime:** Orca CLI `1.4.284` (`state=ready`, `reachable=True`), Python 3 stdlib only
- **Isolated Acceptance Workspace:** `release-evidence/v4-live-acceptance/`
- **Deterministic Regression Suite:** `python3 -m unittest tests/test_v4_regressions.py -v` — **18 / 18 PASSED**

---

## Summary Table (`V4-01` through `V4-08`)

| ID | Scenario | Status | Orca Run / Task / Dispatch IDs | Evidence Path |
| :--- | :--- | :--- | :--- | :--- |
| `V4-01` | Small fix on a large project | **Pass** | `run_410d6d395e40` / `task_1ab85867ab0d` / `ctx_9ae173fdce71` (`claude`) | `projects/2026-12-02-pitch-ranker/artifacts/banner.py`, `BRIEF.md` |
| `V4-02` | Big request with a real scope decision | **Pass** | `run_410d6d395e40` / `task_48552e5a2b69` (`ctx_a2350d612f2e`), `task_538dc352be17` (`ctx_1f1acf622b80`) (`claude`) | `projects/2026-12-02-pitch-ranker/discovery/QUESTION-01.md`, `BRIEF.md` (Section 4) |
| `V4-03` | Parallel work with a dependency & incomplete handoff gate | **Pass** | `run_1d14363b2392` / `T-3A` (`task_1a9e175b12ce`/`ctx_95b4db921ad0`), `T-3B` (`task_30e697979a06`/`ctx_c3ff80925618`), `T-3C` (`task_43cf8598ed25`/`ctx_f2cf9852e52a`) | `projects/2026-12-02-pitch-ranker/handoffs/HANDOFF-01..03*.md`, `verification/evidence/incomplete-handoff-gate.json`, `FINAL_DELIVERABLE/ranker_cli.py` |
| `V4-04` | Replayable verification & independent Gauge review + round cap | **Pass** | `run_1d14363b2392` / Gauge R1 (`task_cd410c40e450`/`ctx_c7145902f681`, `codex`), Forge Fix (`task_2c45aa0e638d`/`ctx_ace4e01561cc`, `claude`), Gauge R2 (`task_65cb0cedb2ed`/`ctx_3a8e8f61e9f9`, `codex`) | `projects/2026-12-02-pitch-ranker/verification/RECIPE-tiebreaker.md`, `verification/evidence/RECIPE-tiebreaker-{baseline,after}.txt`, `qa/REVIEW-round-{1,2}.md`, `tests/test_v4_regressions.py` |
| `V4-05` | Approval verifier regressions (added/removed/modified, superseding, round 10 > 9) | **Pass** | Local deterministic suite + live `atlas verify-approval` | `tests/test_v4_regressions.py` (`TestV4ApprovalRegressions`, 10/10 passed), `qa/REVIEW-round-2.md` |
| `V4-06` | Interrupted work, fresh resume & idempotent second reconciliation | **Pass** | `run_c3c1ec587812` / `T-6A` (`task_d5113a13aa65`/`ctx_874f7cb19faf`), `T-6B` (`task_7e17167b1ab9`/`ctx_077309874282`), `T-6C` stopped (`task_72fbb13d3261`/`ctx_156f9555d4d0`) -> retried (`ctx_548c38b869cb`) | `projects/2026-12-02-recovery-demo/.atlas-reconcile-state.json`, `handoffs/HANDOFF-01..03*.md`, `artifacts/part_{a,b,c}.txt` |
| `V4-07` | Durable intake loop (dedup, distinct report, restart, execution & closure) | **Pass** | Linked to `task_1ab85867ab0d` / `run_410d6d395e40` | `.atlas-intake/queue.json` (`RPT-0001` closed w/ verified evidence, `RPT-0002` separate) |
| `V4-08` | Candidate-bound CI gate | **Pass** | Live `atlas verify-approval --ci-status-file` on manifest `d2d8d7f679c6...` + deterministic suite | `projects/2026-12-02-pitch-ranker/verification/evidence/v4-08-ci-gate-results.json`, `tests/test_v4_regressions.py` (`TestV4CIGate`, 4/4 passed) |

---

## Scenario Details

### V4-01 — Small Fix on a Large Project
- **Command:** `atlas "Fix the typo 'Hackathon Pitch Rankr' -> 'Hackathon Pitch Ranker'..." --workspace release-evidence/v4-live-acceptance --project 2026-12-02-pitch-ranker --mode worker --agent claude`
- **Actual Result:** Atlas updated `artifacts/banner.py`, verified `python3 artifacts/banner.py` → `# Hackathon Pitch Ranker`, and updated `BRIEF.md`. No grilling, no new PRD, and no Helm / `WORKSTREAMS.md` created.

### V4-02 — Big Request With a Real Scope Decision
- **Step 1 (`ctx_a2350d612f2e`):** Atlas inspected `BRIEF.md` and `artifacts/scorer.py`, wrote one focused consequential question with a recommended answer and trade-off analysis to `discovery/QUESTION-01.md`, and paused before dispatch.
- **Step 2 (`ctx_1f1acf622b80`):** After receiving the user's answer, Atlas logged the decision in `BRIEF.md`, added stable IDs `AC-03` and `AC-04`, populated all five required sections of the Execution Summary in `BRIEF.md` Section 4, created `verification/RECIPE-tiebreaker.md`, and recorded the baseline `FAIL` (`AlphaBot,BetaVision,GammaSync`) in `verification/evidence/RECIPE-tiebreaker-baseline.txt`.

### V4-03 — Parallel Work With a Dependency & Incomplete Handoff Gate
- **Parallel Execution (`run_1d14363b2392`):** `T-3A` (`ctx_95b4db921ad0`) and `T-3B` (`ctx_c3ff80925618`) ran concurrently with exclusive file ownership while dependent `T-3C` (`task_43cf8598ed25`, `--deps '["task_1a9e175b12ce","task_30e697979a06"]'`) remained `pending`.
- **Handoff Gate:** `atlas verify-handoff` returned exit `2` (`INCOMPLETE`) on a probe handoff with a missing output file and `TBD` verification (`verification/evidence/incomplete-handoff-gate.json`), and exit `0` (`VERIFIED`) on `HANDOFF-01-forge.md` and `HANDOFF-02-quill.md`. Only then did `T-3C` (`ctx_f2cf9852e52a`) run and assemble `FINAL_DELIVERABLE/ranker_cli.py`.

### V4-04 — Replayable Verification & Independent Gauge Review
- **Replayable Recipe:** `verification/RECIPE-tiebreaker.md` failed before the fix (`AlphaBot,BetaVision,GammaSync` in `RECIPE-tiebreaker-baseline.txt`) and passed afterward (`BetaVision,AlphaBot,GammaSync` in `RECIPE-tiebreaker-after.txt`).
- **Gauge R1 (`codex`, `ctx_c7145902f681`):** Independently checked Spec Compliance (`AC-01`..`AC-04`) and Quality separately, caught the seeded banner defect (`# Hackathon Pitch Ranker (DRAFT)`), and logged structured finding `F-01` with `CHANGES_REQUIRED`.
- **Owner Fix (`claude`, `ctx_ace4e01561cc`) → Gauge R2 (`codex`, `ctx_3a8e8f61e9f9`):** Forge fixed `FINAL_DELIVERABLE/ranker_cli.py`, Gauge rechecked and published `qa/REVIEW-round-2.md` (`APPROVED`, complete 4-file SHA-256 manifest `d2d8d7f679c606caadbe1e076a08d97e9c8575473cc6e1576f6a356f41e4257f`). `atlas verify-approval` exited `0` (`VALID`).
- **Round Cap:** Verified in `TestV4ApprovalRegressions::test_round_cap_exceeded_prevents_approval` (`Round: 5 of 4` → exit `2`, `ROUND_CAP_EXCEEDED`).

### V4-05 — Approval Verifier Regressions
- Fixed both published v3 bugs and verified via `tests/test_v4_regressions.py`:
  - Complete approved package passes (`exit 0`).
  - Added unreviewed file in `FINAL_DELIVERABLE/` fails (`ADDED_UNREVIEWED`, `exit 2`).
  - Removed file fails (`MISSING`, `exit 2`) and modified file fails (`MODIFIED`, `exit 2`).
  - Newer `CHANGES_REQUIRED` supersedes older `APPROVED` (`SUPERSEDED_OR_NOT_APPROVED`, `exit 2`).
  - Round 10 sorts numerically after Round 9 (`round 10 > round 9`).
  - Separate package reports do not supersede `FINAL_DELIVERABLE`; Vex supplements outside `FINAL_DELIVERABLE/` do not invalidate approval; historical v3 acceptance report remains readable and passes (`exit 0`).

### V4-06 — Interrupted Work, Fresh Resume & Idempotent Reconciliation
- In `run_c3c1ec587812`, `T-6A` and `T-6B` completed with verified handoffs while `T-6C` (`ctx_156f9555d4d0`) was interrupted mid-flight via `orca orchestration worker-stop` (`state: stopped`, `alreadySettled: false`).
- `atlas reconcile #1` identified `T-6A` and `T-6B` as `REUSE_VERIFIED_OUTPUT` and only `T-6C` as `RETRY_ELIGIBLE`.
- Retried only `T-6C` (`--retry-of ctx_156f9555d4d0` → `ctx_548c38b869cb`), which succeeded (`HANDOFF-03-c.md`).
- `atlas reconcile #2` and `#3` both returned `actions_needed: []` with zero duplicate dispatches and all verified outputs preserved.

### V4-07 — Durable Intake Loop & Optional Connector
- Submitted `SRC-V4-01` twice → deduplicated into one canonical `RPT-0001` retaining both submissions and evidence links.
- Submitted distinct report `SRC-V4-02` with similar wording → remained separate as `RPT-0002`.
- Linked `RPT-0001` to `task_1ab85867ab0d`, verified persistence across fresh CLI invocation, executed via Atlas (`V4-01`), and closed `RPT-0001` via `atlas intake close` with verified evidence.
- **Optional Connector Coverage:** `atlas intake sync-github --repo iliekhotdogs/orca-consulting-firm` ran cleanly with explicit `read-only` permissions (`synced: []`, 0 open issues on the private repo).

### V4-08 — Candidate-Bound CI Gate
- Exercised `atlas verify-approval --ci-status-file` against live approved manifest `d2d8d7f679c6...` (`v4-08-ci-gate-results.json`) plus `TestV4CIGate`:
  - Pending required check → exit `2`, `CI_PENDING`, `ready_to_merge: false`.
  - Failed required check → exit `2`, `CI_FAILED`, `ready_to_merge: false`.
  - Passing checks on older candidate → exit `2`, `STALE_CI_CANDIDATE`, `ready_to_merge: false`.
  - Passing checks on exact current candidate → exit `0`, `VALID` / `CI_PASSED`, `ready_to_merge: true`, `merge_authorized: false`.
- **GitHub Actions CI Status:** No GitHub Actions workflow is configured on `iliekhotdogs/orca-consulting-firm`; CI gate behavior was exercised via local structured check-run files (`--ci-status-file`) and unit tests.
