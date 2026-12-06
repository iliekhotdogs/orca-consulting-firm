# Reliable local Atlas delivery: implementation report

All work is local commits on `feat/reliable-local-delivery`, in the worktree `~/orca/atlas-reliable-delivery`.
Nothing was pushed, no PR was opened, `install.py` was not run against the owner's setup, and `~/.orca/**` and
`~/.agents/skills/atlas` were not touched. Live runs A and B were not run, because each needs separate owner authorization.

## SHAs

| Ref | SHA |
|---|---|
| BASELINE (`origin/main`, branch base) | `1aabbc80774d9f148860c3458307645d68b4c333` |
| CURRENT_MAIN (owner's local `main`, read only, not used as base) | `6619855221625865aa884d3a57a077407f86174c` |
| Final HEAD | `4aa68c4fc99fb8af741f7e057e6b11cb29b34e83` |

| PR | Commits |
|---|---|
| PR 0 plan-review trigger | `9df7609` |
| PR 1a watcher, wakes, reattach, delivery | `d80370e`, `2f13546` |
| PR 1b classes, cancel, retry budget, cleanup | `00c07da`, `4aa68c4` |
| PR 2 checkout ownership, local completion | `6adb318` |
| PR 3 reviewer availability, evidence, drift | `c692e6c` |

## Test runs

| Run | Result | File |
|---|---|---|
| Baseline suite | 105 tests OK | `evidence/00-baseline.txt` |
| macOS, Python 3.12, final HEAD | 144 tests OK | `evidence/final-tests.txt` |
| Linux (`docker python:3.12`, Python 3.12.16, git 2.47.3), final HEAD | 144 tests OK | `evidence/linux-tests.txt` |

Reproduce-first: each new test file was also run against BASELINE (`evidence/PR*/baseline-fails.txt`).

| File | Fails on baseline | Passes on baseline (guards for behavior that must not change) |
|---|---|---|
| PR 1a | 11 of 12 | `test_fault_hooks_inert_outside_tests` |
| PR 1b | 6 of 6 (before the follow-up tests were added) | none |
| PR 2 | 5 of 7 | `test_conflict_paths_use_existing_runbook`, `test_dry_runs_are_read_only` |
| PR 3 | 9 of 10 | `test_round_two_requires_changes_requested` |

## Assertions, tests and results

All results are from the final HEAD on macOS and Linux.

| PRD assertion | Test | Result |
|---|---|---|
| **PR 0** open_contracts schema, template default, unknown jobs rejected | `test_pr0_plan_review.test_open_contracts_schema` | PASS |
| Big / Focused / contracts / brief trigger matrix; lint reports reasons | `test_plan_review_required_matrix` | PASS |
| Brief `Plan review: required` override | `test_brief_plan_review_override` | PASS |
| **PR 1a** Dropped wakes: watcher alone advances; no model verbs | `test_pr1a_watch_delivery.test_watch_advances_after_dropped_wake` | PASS |
| Single watcher, backoff schedule and reset | `test_watch_single_instance_and_backoff` | PASS |
| Watcher exits (halted, idle, judgment, timeout) and installs nothing | `test_watch_exit_conditions_and_installs_nothing` | PASS |
| Wake claim sent once; crash after intent never resends | `test_wake_claim_once_and_crash_safe` | PASS |
| Failed send still leads to a single resume | `test_wake_fallback_single_resume` | PASS |
| Exact-run reattach; runtime/host mismatch blocks | `test_exact_run_reattach_and_host_blocker` | PASS |
| Crash after accepted launch: one launch | `test_after_launch_accept_one_launch` | PASS |
| Crash after git merge: no replayed merge | `test_after_git_merge_no_replay` | PASS |
| Resume exit code 0 on partial progress | `test_resume_exit_code_on_partial_progress` | PASS |
| Fault hooks inert outside tests | `test_fault_hooks_inert_outside_tests` | PASS |
| Plan/review launch recovery after crash | `test_plan_and_review_launch_recovery` | PASS |
| Delivery receipt once, then every command is a no-op | `test_delivery_once_then_noop` | PASS |
| **PR 1b** Class table | `test_pr1b_lifecycle.test_classes` | PASS |
| failed_live frees its slot for a 5th job and is never retried (PRD name `test_capacity_classes_and_fifth_job`) | `test_failed_live_frees_slot_and_is_never_retried` | PASS |
| Cancel persisted before the first stop; only exact live attempts stopped; foreign run skipped; second cancel makes no new stops (`test_cancel_persist_first_exact_targets`) | `test_cancel_persists_first_and_stops_only_exact_live` | PASS |
| After cancel, wave/review/resume start nothing and make no Orca calls (`test_canceled_run_starts_nothing`) | same test | PASS |
| Check fail 1 → one relaunch; fail 2 → `atlas diagnose` blocker; re-cut order resets (`test_retry_budget_and_diagnose_threshold`) | `test_check_failure_budget_then_diagnose` | PASS |
| One launch retry maximum | `test_launch_retry_budget` | PASS |
| Cleanup blocks on live worker, dirty tree, moved tip and attached terminal; removes when all conditions hold | `test_cleanup_conditions` | PASS |
| Deliver succeeds with a retained terminal and lists `cleanup_deferred` (`test_delivery_with_deferred_cleanup`) | `test_delivery_not_blocked_by_live_terminal` | PASS |
| **PR 2** Staggered Scout handoff commits only declared paths; unrelated file stays dirty and unstaged; zero `git stash` | `test_pr2_checkout.test_staggered_scout_handoff_preserves_unrelated_edits` | PASS |
| An overlapping dirty path blocks the merge and is left untouched | `test_overlapping_dirty_path_blocks_merge` | PASS |
| Base pinned to the HEAD sha; unique worktree names; moving the branch changes nothing | `test_isolated_base_pinned_to_sha` | PASS |
| Clean merge is mechanical; a conflict is left as FORGE-MERGE expects with no extra start | `test_conflict_paths_use_existing_runbook` | PASS |
| Mechanical, neutral-Forge and gate paths (code unchanged) | existing `test_atlas_reconciliation.*` | PASS |
| Pending release: finish, review preflight and deliver succeed; `pending_remote`; zero `git push`/`gh` calls | `test_pending_release_does_not_block_local_delivery` | PASS |
| Lint rejects a local job that needs a remote job | `test_local_job_cannot_need_remote_job` | PASS |
| Four dry-run commands leave files, refs, index and worktrees identical, with zero mutating Orca calls, on empty and populated ledgers | `test_dry_runs_are_read_only` | PASS |
| Stock template lints; `repo:` ownership enforced (`test_template_and_repo_outputs`) | existing `test_v6_remediation` D-1 and `test_fishbone_repo_outputs.*` | PASS |
| **PR 3** {codex, antigravity, claude} → claude reviewer written to FISHBONE; no probe | `test_pr3_review.test_reserve_third_vendor` | PASS |
| {codex, antigravity} → authors moved to codex, antigravity reviews; lint passes; Scout launches as codex | `test_two_vendors_reassign_authors` | PASS |
| Discovery fails → `discovery: unavailable`, no gate; {codex} → one task-create plus one gate-create; replay makes zero calls | `test_vendor_fallback_and_single_gate` | PASS |
| Reserved reviewer `not_started` → one gate, no author-vendor fallback | `test_reserved_reviewer_launch_failure_gates_once` | PASS |
| Early review, missing Browser check, missing or empty CHK, two verdicts, two Candidates, APPROVED+FAIL, wrong dispatch, edited report, stale HEAD → each fails closed | `test_review_evidence_fail_closed_matrix` | PASS |
| 101 newer messages → found at limit 200; repeat review launches nothing | `test_completion_recovery_beyond_first_page` | PASS |
| Duplicate review → 1 launch; round 2 on the same sha refused; round 3 → "escalate: two rounds used" | `test_review_dedup_and_round_guards` | PASS |
| Round 2 without CHANGES_REQUIRED refused | `test_round_two_requires_changes_requested` | PASS |
| Round 2 lists only changed paths and affected CHKs; a UI change adds Browser checks | `test_round_two_scope` | PASS |
| Installed SKILL.md edit → `PARITY: DRIFT (SKILL.md (diverged))`; template edit → drift naming it | `test_doctor_detects_skill_and_asset_drift` | PASS |
| §11 keep-working list and every pre-existing test | full suite | PASS (144) |

## Deviations

1. **P1a-R5 resubmit sub-rule not implemented.** If the request is absent and the task is missing, the attempt still blocks instead of resubmitting with `--retry-request`. An existing safety test asserts the block, and blocking is the safe side.
2. **Late native wakes.** An Orca `worker_done` that arrives after delivery still gives Atlas one turn in Home Chat. `atlas resume` then returns `delivered` with zero Orca calls.
3. **P1b test names differ** from the PRD. The mapping is in the table above.
4. **P2-R1 batch rule.** A new writer is isolated whenever another writer may still change the checkout. Within a single batch, only parallel Forges isolate each other, so a Scout and a Quill started together share the checkout. This is baseline behavior, which `test_rg3_rg4…` asserts, and the PRD's literal rule says nothing about same-batch non-Forge writers.
5. **P2-R2.** The new test covers the clean-merge and conflict-handoff edges. The mechanical, neutral-Forge and gate paths are covered by the existing reconciliation tests, since that code did not change.
6. **P3-R4 step 2 skipped.** There is no `worker-show` completion-message lookup because the real field name is unknown. Recovery goes straight from the saved message to inbox paging (100 → 1600).
7. **P3-R7 HANDOFF.md not restructured.** `verify-handoff` parses the current section names, and renaming them would break every handoff check. Review orders are lean: AC, candidate, outcome evidence path, changed paths, required checks and per-job evidence paths.
8. **Choices the PRD left open:**
   - The gate answer is recorded with `atlas plan-vendors <P> --resolve install|accept|skip`. `accept` writes `accepted_same_vendor` on the reviewer. `skip` lets `deliver` proceed without approval.
   - A check's inputs are declared with a `[paths: a, b]` suffix. A check without one is always rerun in round 2.
   - User-facing AC and UI paths are detected with a keyword and file-suffix heuristic, marked `shortcut:` in the code.
   - Round 2's order is generated by the CLI. An optional `orders/REVIEW-2.md` is appended as notes.
9. **Existing tests changed on purpose:**
   - `test_v6_wave.test_linked_checkout…`: the base is now the sha.
   - `test_v6_wave.test_full_loop…`: an unrelated dirty file no longer blocks the merge and stays unstaged.
   - `test_v6_remediation.test_rg7…`: claude is now the third-vendor reviewer (finding F10 fixed).
   - `test_v6_remediation.test_candidate_bound_approval…`: the order and report gained required checks.
   - `test_pr1a…backoff`: the watcher timeout went from 0.3 s to 2 s because the git tracer slows each tick.
10. **Cancel bug found and fixed during the report pass** (`4aa68c4`). Before the fix, a second `run_id` in the ledger made every entry look foreign, so cancel stopped nothing. Cancel now targets the `run-current` run.

## Open live dependencies (need live run A/B, not verified offline)

- **P1a-R4:** whether `orca orchestration send --to run:<id>` actually wakes the Home Chat coordinator. The offline fake only records the send.
- **P3-R1:** whether Orca accepts `--agent claude --model claude-opus-5-5` and `claude-sonnet-5-5`. If it reports different IDs, update `models.json` and record the change.
- **Real Orca formats the fake copies from my notes:** the `--base-branch <sha>` argument for `new-top-level` worktrees, the `agent installed --json` shape, the `gate-create --options` JSON array, and the inbox `worker_done` payload fields.

## Measures

| Measure | Offline fixture | Live A | Live B |
|---|---|---|---|
| Worker starts | 3 for a 3-job board with all wakes dropped (`test_watch_advances_after_dropped_wake`) | unavailable | unavailable |
| Atlas model turns after brief approval | unavailable (no model in the fixture) | unavailable | unavailable |
| Owner prompts after brief approval | unavailable | unavailable | unavailable |
| Duplicate events consumed | unavailable | unavailable | unavailable |
| Wake-to-dispatch seconds | unavailable (fixture backoff is artificial) | unavailable | unavailable |
