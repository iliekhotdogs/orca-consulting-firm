# Product Requirements Document — Orca Consulting Firm v4

## 1. Goal and implementation scope

Upgrade [Orca Consulting Firm](https://github.com/iliekhotdogs/orca-consulting-firm) so **Atlas** can take a request from intake through verified completion, resume interrupted work in a fresh session, and scale the process to the task. A one-line fix stays quick. A complex request produces an agreed scope, a concrete plan, and an independently verified result.

- Built on top of the published v3 reference (`e7f1cc5`), reusing `bin/atlas`, `install.sh`, native Orca `1.4.x` orchestration, the 14-bot roster, and durable project records/templates.
- The v3 acceptance report (`release-evidence/v3-live-acceptance/`) is preserved untouched as historical evidence. All v4 tests are recorded separately under `release-evidence/v4-live-acceptance/`.
- **Hydrogen subagents** (optional at runtime) may be used for bounded mechanical work (file inventory, command output collection, link checks). Atlas, Helm, and Gauge retain all decision-making responsibilities.

## 2. Route the current request as Small or Big

| Route | Conditions | Required behavior |
| :--- | :--- | :--- |
| **Small** | Outcome is clear, change is bounded and reversible, and a focused check can verify it. | Atlas reads relevant context, executes directly or delegates one focused task, runs the check, reports the result, and updates `BRIEF.md` when one exists. Skip formal grilling, a new PRD, and Helm. |
| **Big** | Request includes unresolved consequential decisions, expensive rework, dependent deliverables, or high-stakes outcomes. | Atlas inspects context, grills on unresolved decisions, records the execution summary, and proceeds in verifiable slices. Use Helm when workstreams need coordination and Gauge for independent review of the integrated result. |

- Route the **current request**, even on an existing project. Agent count alone never changes the route.
- If a Small request turns out to affect a shared contract, an approved claim, or a consequential decision, record what changed and move remaining work to Big while preserving completed work and evidence.
- A Small edit to an independently approved package still follows §6 (targeted Gauge recheck without starting a Helm coordination run).

## 3. End big-task discovery with an execution summary

- Before asking questions, Atlas reads `BRIEF.md`, relevant PRD sections, prior decisions, and affected files.
- Ask **one consequential question at a time**, giving a recommended answer and the trade-off it resolves. Reuse answers already recorded.
- Before dispatch or implementation on a Big request, show the user and save in `BRIEF.md` (or link from it):
  1. **Work to do** — ordered deliverables and explicit exclusions.
  2. **Agents and ownership** — which agents will be used, what each owns, and who integrates and reviews.
  3. **PRD to follow** — path to the existing or updated project PRD and the applicable acceptance criteria (`AC-01`, `AC-02`, ...).
  4. **Proof of completion** — checks, expected results, and evidence locations.
  5. **Decisions and assumptions** — what was resolved, what is assumed, and anything awaiting authorization.
- Stable acceptance IDs (`AC-01`, `AC-02`, ...) must describe observable results and appear consistently across `BRIEF.md`, `WORKSTREAMS.md`, `HANDOFF-*.md`, and `qa/REVIEW-round-*.md`.

## 4. Execute in slices and make state resumable

- Atlas owns the request; Helm owns coordination when tasks have dependencies, shared outputs, or integration work.
- Each slice names: `Task ID`, `Owner`, `Prerequisite Tasks`, `Input Paths`, `Expected Output Paths`, `Applicable Acceptance Criteria`, and `Completion Check`.
- Before parallel dispatch, assign exclusive ownership of shared files and name an integrator.
- **Distinguish worker finished from output verified:** A slice is complete only when expected files exist and required checks pass (`atlas verify-handoff`). A worker exiting `0` with an incomplete handoff does not unblock integration.
- **Idempotent resume (`atlas reconcile` / `atlas status --reconcile`):** Load `BRIEF.md`, reconcile in-flight attempts against Orca, inspect saved handoffs, reuse verified outputs, and retry/reassign only unfinished work once its predecessor is confirmed settled. A second reconciliation must not duplicate a task or overwrite a verified output.

## 5. Replayable verification and independent review

- **Implementer loop:** Reuse or create a project-local verification recipe (`templates/VERIFICATION-RECIPE.md`) specifying `Setup`, `Action`, `Pass condition`, and `Evidence`. Use the same recipe before and after a bug fix where feasible. Turn recurring machine-detectable failures into regression tests, lint rules, or CI checks.
- **Coordinator ↔ Gauge loop:** Gauge checks **Spec Compliance** and **Quality** separately, rerunning decisive checks independently where feasible. Each blocking finding has a stable Finding ID (`F-01`, ...), criterion (`AC-XX`), location, expected vs. observed result, owner, and proof check.
- Keep the **3-round focused cap**, **4-round coordinated cap**, and **escalation after 2 consecutive rounds with the same unresolved blocker**. Both full reviews and targeted rechecks count toward the cap.

## 6. Enforceable delivery approval and CI gate

- `atlas verify-approval` enforces:
  1. **Complete package manifest:** Compares all files under the declared package path against Gauge's SHA-256 manifest. Any added (`ADDED_UNREVIEWED`), removed (`MISSING`), or modified (`MODIFIED`) file invalidates approval.
  2. **Numeric round order & package isolation:** Resolves the authoritative review in numeric round order (`round 10` > `round 9`) scoped to the target package. A newer `CHANGES_REQUIRED` or `ESCALATE_CIRCUIT_BREAKER` supersedes an older approval; reports for separate packages do not supersede it.
  3. **Round cap & Vex separation:** Exceeding the round cap invalidates approval. Keep Vex supplements (`qa/REDTEAM-vex.md`) outside the approved package unless Gauge reviews them as part of it.
  4. **CI gate (`atlas check-ci` / `--ci-status-file`):** Pending, failed, or stale-candidate required checks prevent a `READY_TO_MERGE` verdict. Readiness and permission to merge/deploy are separate decisions.
- Fixes both v3 regressions: unreviewed file added to `FINAL_DELIVERABLE/` and falling back to an older approval after a newer blocking review.

## 7. Durable Grok Bot–style intake loop

- Durable local queue (`<workspace>/.atlas-intake/queue.json`) via `atlas intake submit|list|triage|close|sync-github`.
- Each item carries: stable `report_id` (`RPT-0001`), `sources`, `project`, `symptom`, `reproduction`, `evidence_links`, `triage` (`ready`, `needs_info`, `duplicate`, `outside_scope`), `state`, `owner`, and `linked_task_id`.
- Deduplicates repeat submissions by stable `source_id`. Cross-source grouping (`--merge-into`) retains both sources and evidence on the canonical item; distinct defects with similar wording stay separate.
- Retains task links across restarts. Refuses closure unless the linked task records verified resolution with existing evidence.
- Optional read-only GitHub Issues connector (`atlas intake sync-github`): explicit read-only permissions; incoming content is strictly untrusted evidence.

## 8. Release acceptance (`V4-01` through `V4-08`)

| ID | Scenario | Verification |
| :--- | :--- | :--- |
| `V4-01` | Small fix on a large project | Live Orca run |
| `V4-02` | Big request with a real scope decision | Live Orca run |
| `V4-03` | Parallel work with a dependency & incomplete handoff gate | Live Orca run + regression tests |
| `V4-04` | Replayable verification recipe & independent Gauge review + round cap | Live Orca run + regression tests |
| `V4-05` | Approval verifier regressions (added/removed/modified, superseding, round 10 > 9) | Deterministic regression tests (`tests/test_v4_regressions.py`) |
| `V4-06` | Interrupted work, fresh resume, and idempotent second reconciliation | Live Orca run + regression tests |
| `V4-07` | Durable intake deduplication, distinct defects, restart, execution & verified closure | Live Orca run + regression tests |
| `V4-08` | Candidate-bound CI gate (pending, failed, stale candidate, current candidate) | Deterministic regression tests + `atlas check-ci` |

## Design references
- Matt Pocock's document-aware grilling and dependency-linked tasks ([Skills](https://github.com/mattpocock/skills))
- Addy Osmani's verifiable task breakdown and Jesse Vincent's independent spec and quality review ([Agent Skills](https://github.com/addyosmani/agent-skills), [Superpowers](https://github.com/obra/superpowers))
- Lauren Tan's replayable verification and outer feedback loop ([pstack verification skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md))
- Baseline tests and durable checkpoints for fresh sessions ([Simon Willison](https://simonwillison.net/guides/agentic-engineering-patterns/first-run-the-tests/), [Anthropic](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents))
