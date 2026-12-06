# Reliable local Atlas delivery: implementation report

All work is local commits on `feat/reliable-local-delivery`, in the worktree `~/orca/atlas-reliable-delivery`.
`install.py` was not run against the owner's setup, and `~/.orca/**` and `~/.agents/skills/atlas` were not touched.
The owner authorized live runs A and B, and PRs only if both passed. Both passed (see "Live acceptance").

## SHAs

| Ref | SHA |
|---|---|
| BASELINE (`origin/main`, branch base) | `1aabbc80774d9f148860c3458307645d68b4c333` |
| CURRENT_MAIN (owner's local `main`, read only, not used as base) | `6619855221625865aa884d3a57a077407f86174c` |
| Final HEAD | see `git log`; the live fixes follow `985bcf5` |

| PR | Commits |
|---|---|
| PR 0 plan-review trigger | `9df7609` |
| PR 1a watcher, wakes, reattach, delivery | `d80370e`, `2f13546` |
| PR 1b classes, cancel, retry budget, cleanup | `00c07da`, `4aa68c4` |
| PR 2 checkout ownership, local completion | `6adb318` |
| PR 3 reviewer availability, evidence, drift | `c692e6c` |
| Live-run fixes | `032a15c`, `c8fa19c`, `862401c`, `b20fc5a`, `f9399a7`, `5bdbb18` |
| Merge of origin/main `d1edea7` (#17 plan guards) | `8a63652` |

## Test runs

| Run | Result | File |
|---|---|---|
| Baseline suite | 105 tests OK | `evidence/00-baseline.txt` |
| macOS, Python 3.9.6, final HEAD | 151 tests OK | `evidence/final-tests.txt` |
| Linux (`docker python:3.12`, Python 3.12.16, git 2.47.3), final HEAD | 151 tests OK | `evidence/linux-tests.txt` |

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
| §11 keep-working list and every pre-existing test | full suite | PASS (151, including origin/main's `test_plan_guards`) |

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

## Live acceptance

Both runs used real Orca workers on this Mac, with the branch's `bin/atlas` run directly. The coordinator was this
Claude session following the branch's `skills/atlas/SKILL.md`. Project: `2026-12-05-csv-import` (Big route; FB-01
Scout, FB-02..04 Forge, FB-05 `requires: release`). Evidence: `evidence/live-a/`, `evidence/live-b/`.

### Run A (`~/orca/live-accept-2026-12-05-a`, Orca run `run_3667006553c6`): PASS

| Assertion | Result |
|---|---|
| Plan review before any job | PLAN-1 (claude/claude-opus-5-5) returned PLAN CHANGES; findings applied, acked, then wave 1 started |
| 1 start per FB-01..04 | 4 job workers (Scout antigravity, Forges codex) |
| Writers isolated, base pinned to the HEAD sha | FB-01..03 worktrees at `614311c`; FB-04 alone in the shared checkout |
| Merges | 3 mechanical `git-merge`s, 1 FB-04 handoff commit; 0 `git stash` |
| 1 final review | REVIEW-1 (claude/claude-opus-5-5) APPROVED candidate `5301df4` |
| Delivery | 1 delivery; `pending_remote: [FB-05]`; cleanup deferred for 3 live terminals; replayed `deliver`/`resume` return `delivered` |
| Remote calls | 0 (repo has no remote) |
| Owner nudges | 0. Every step was driven by a native `worker_done` or the watcher's `handoff` wake (4 wakes, 1 per judgment) |

### Run B (`~/orca/live-accept-2026-12-05-b`, fresh Orca run `run_14a879932905`): PASS

| PRD §9 step | Result |
|---|---|
| 1. Scout first, then the wave | FB-01 in the shared checkout; FB-02/03 isolated (needed fix `f9399a7`/`5bdbb18`) |
| 2. `after_launch_accept` on FB-02 | exit 137 with `intent` only; rerun recovered `ctx_c16d335c07de`; no second start |
| 3. `after_git_merge` on the first integration | exit 137 after merge `915928a`; rerun closed FB-02 as `already-ancestor`; 1 merge |
| 4. Duplicate `worker_done` | Orca refuses a forged `worker_done` (`worker_identity_changed`) but delivers a rejection mail to the coordinator; that wake ran `resume`: `idle`, refs/status/ledger unchanged |
| 5. Suppressed final Gauge wake | the native `worker_done` was ignored; the watcher collected the review (`watch.log`: `progressed`, `wake: sent`) and its `handoff` woke the session |
| 6. Keep-open, then cleanup | `worker-keep-open` → cleanup refused (`liveness is 'live'`); `worker-release` closed the chat worker → cleanup removed the worktree |
| 7. Post-delivery wake | re-sent `handoff` → `resume` returned `delivered`; file/ref/status snapshot unchanged |
| Totals | 6 workers (1 per job + plan + review), 2 merges (1 per worker sha), 1 review, 0 remote calls |

**P1a-R4:** a `status` mail to `run:<id>` does not wake an idle coordinator (Orca: "Status never wakes"). A
`handoff` does. The watcher now sends `handoff` (`032a15c`). Zero-nudge: met in both runs.

### Defects found live and fixed

| Commit | Defect | Test |
|---|---|---|
| `032a15c` | Watcher woke with `status` mail, which Orca never delivers as a wake | `test_wake_claim_once_and_crash_safe` asserts `handoff` |
| `032a15c` | The watcher's `resume` started jobs on a Big board before the required plan review | `test_big_wave_waits_for_plan_review_ack` |
| `c8fa19c`, `862401c` | Pre-existing strict checks rejected normal worker output: a handoff listing its own evidence, `artifacts/<FB>.md` (which `templates/WORK-ORDER.md` asks for), an evidence screenshot, and `- **Result:** PASS` evidence | `test_handoff_may_list_its_own_evidence` |
| `b20fc5a` | The compiled review order named Candidate/Verdict but not their form, the Round line or the allowed verdicts; the reviewer wrote `Verdict: PASS` and approval failed closed | `test_plain_fields_parse_but_unknown_verdict_blocks` |
| `f9399a7`, `5bdbb18` | A Scout writing in the shared checkout made "commit the project folder first" refuse every isolated launch | `test_staggered_scout_handoff_preserves_unrelated_edits` (fails on `5bdbb18^^`) |

Old fixtures with no route (treated as Big since PR 0) now declare `Focused`, so the new plan gate does not apply to them.

### Merge with origin/main

origin/main moved during this work: #17 added a Big-route gate on a hand-written `qa/PLAN.md` and `--skip-plan-check`.
The merge (`8a63652`) keeps both routes. A wave starts when the newest `PLAN-<n>` from `atlas plan-review` is acked or a
non-blocking `qa/PLAN.md` exists. A blocking `qa/PLAN.md` raises, a running plan review makes the wave wait, and with
neither present the wave raises with both routes named. The live runs predate this merge. Their path (acked `PLAN-1`)
is unchanged by it, and the merged suite covers both routes.

### Live deviations

1. The installed skill was not reinstalled. The coordinator followed the branch's SKILL.md and ran the branch's `bin/atlas`.
2. Run A: the first attempt was reset after finding the plan-gate bug. Its run was reused. Run A's report-header fix needed one
   extra dispatch (`ctx_cf2f6ab8b6c0`), which asked the reviewer to rewrite its header. Approval used the original completion.
3. Run B reused the project at its post-plan-review commit (`614311c`) in a fresh clone. It ran its own plan review (PLAN OK).
4. Run B step 1: FB-01 had already finished before FB-02 launched, so its outputs were uncommitted but the Scout was no longer live.
   Both cases (live and finished-but-not-integrated) are now covered.
5. Run B step 4: Orca does not allow re-sending another worker's `worker_done`. The rejection mail acted as the duplicate wake.
6. The watcher was disabled (`ATLAS_NO_WATCH=1`) for Run B steps 1–4, so each fault ran at the chosen moment. It was enabled for steps 5–7.
7. Not exercised live: the reviewer gate (`gate-create`). Three vendors were installed, so no gate was needed.

## Open live dependencies (resolved by runs A and B)

- **P1a-R4:** resolved above.
- **P3-R1:** Orca accepted `--agent claude --model claude-opus-5-5` (effective model echoed). `claude-sonnet-5-5` was not launched.
- **Real Orca formats:** `--base-branch <sha>` works for `new-top-level` worktrees; `agent installed --json` matches; the inbox
  `worker_done` payload matched (approval found the completion). `gate-create --options` remains unverified live.

## Measures

| Measure | Offline fixture | Live A | Live B |
|---|---|---|---|
| Worker starts | 3 for a 3-job board with all wakes dropped (`test_watch_advances_after_dropped_wake`) | 7 (4 jobs, plan, review, 1 header-fix follow-up) | 6 (4 jobs, plan, review) |
| Atlas model turns after brief approval | unavailable (no model in the fixture) | unavailable | unavailable |
| Owner prompts after brief approval | unavailable | 0 | 0 |
| Duplicate events consumed | unavailable | 4 watcher wakes after native wakes, all no-ops or same judgment | 2 (rejected `worker_done`, post-delivery replay), 0 changes |
| Wake-to-dispatch seconds | unavailable (fixture backoff is artificial) | unavailable | unavailable |
