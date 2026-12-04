# Recover a local Forge merge conflict

Atlas follows this on a real conflict between two parallel Forge jobs, or when resuming an existing reconciliation. Use the same integration checkout and native Orca Run throughout. Keep reconciliation state under `<project>/.atlas/forge-merge/`, with one `<incoming-FB-ID>.json` state file per incoming job. Keep the original job open and hold dependent work until integration succeeds.

## Plan from the failed ordinary merge

1. For a new receiving job, use the normal local merge first, starting from a clean integration checkout. A successful merge follows normal Fishbone close and wave. For an unmerged index, record the exact `HEAD`, `MERGE_HEAD`, and conflicted paths. Identify the already integrated Forge author from the native wave receipts and the overlapping branch diff. If either author or its completed dispatch is ambiguous, record a blocker. Abort the fresh failed merge with `git merge --abort`, then confirm the recorded target and clean status.
2. Write a JSON input file beside the state. Set `run_id` to the recorded Orca Run, `target` to the captured `HEAD`, and `integration_check` to the actual integration command. Include `left` and `right` objects with `job`, `ref` (full author commit), `dispatch` (native ID from the wave), `handoff` (repo-relative path at that commit), and `check` (the verified branch check command). The `right.ref` must match the captured `MERGE_HEAD`. Supply `mechanical` with `document`, `paths`, `regenerate` and `check` only when a pre-existing deterministic repo procedure covers the affected paths.
3. Run `atlas forge-merge plan <state> --repo <integration-checkout> --input <input>`. Compare `plan.paths` to the captured paths before acting. This saves the exact inputs and commit IDs. If it reports `ordinary` after an actual conflict, stop for the discrepancy. For `mechanical`, start the pinned merge in an isolated checkout at the first parent with `git -c rerere.enabled=false merge -s ort --no-ff --no-commit <incoming-commit>`. Run `atlas forge-merge regenerate <state> --repo <isolated-checkout>`, commit the staged merge, and proceed to verification.

## Launch or recover the neutral Forge

For `reconcile`, use the saved `launch` fields as arguments to native Orca. Launch on the recorded Run, with a new local worktree based on `plan.parents[0]` and a fresh Codex agent.

```sh
orca orchestration worker-start --environment local --run <launch.run> \
  --retry-request <launch.request> --task-title <launch.title> --spec-file <launch.order> \
  --agent codex --worktree new-top-level --repo <launch.repo_selector> \
  --base-branch <first-parent-commit> --name <launch.worktree_name> --json --full
```

On restart or replay, read the state first. If `worker` is present, inspect that exact dispatch and continue from its current status. If only `launch` is present, use `orca orchestration request-show --request <launch.request> --json --full` and the recorded Run's `task-list`/`worker-list`. Match the unique saved task title and exact spec, then confirm Run, task, dispatch and agent from native receipts. A pending or uncertain launch keeps its original request ID and arguments. Follow Orca's recovery guidance for the existing request. An absent request receipt alone is insufficient to conclude there was no launch. If the Run's authoritative records confirm no matching task and no original launch is in flight, submit the saved command with the same request ID. Record a blocker if the lookup is ambiguous.

For a bot-item launch, include `--item <n>` and reuse the same item argument on any recovery call that retries the launch.

Bind the confirmed identity with `atlas forge-merge bind <state> --run <run> --task <task> --dispatch <dispatch> --agent codex`. Once bound, wait for the native question or completion wake. A replayed original job completion follows this saved state instead of creating another worker.

## Handle a product decision

On an Orca question from the bound neutral dispatch, write the report JSON with `question` and `alternatives`, an array of objects with `option` and `impact`. Run `atlas forge-merge gate <state> --dispatch <dispatch> --message <question-message-id> --report <report>`. Submit the saved `gate.argv` unchanged through `orca orchestration`, with `--environment local --json --full`, while bound to the recorded Run. It creates one owner gate on the neutral task with the named options. On an interrupted call, look up its saved request ID and use `gate-list` to find the exact task and question before attempting recovery. Wait for the owner event.

Save `orca orchestration gate-list --environment local --run <run> --task <neutral-task> --json --full` to a receipt file. Run `atlas forge-merge decision <state> --gates <receipt>` to bind the gate ID or record its resolution. A pending gate keeps the integration blocked. For a resolved gate, record the approved choice in `BRIEF.md`. If the owner changed checks, supply `--checks <json-file>` on the decision command that first records the resolution. Map affected job IDs or `integration_check` to the revised commands. Use the saved `gate.message` and `decision.reply_request` with `orca orchestration reply --environment local --json --full --id <message> --retry-request <reply-request> --body-file <reply> --run <run>` to resume the same worker. Save the exact reply body with the owner decision and revised checks before sending it. Use Orca request recovery if the reply receipt is lost.

## Verify and integrate

On successful completion from the bound dispatch, use its isolated checkout and reported commit. Run `atlas forge-merge verify <state> --repo <worker-checkout> --candidate <commit> --dispatch <dispatch>` for a neutral Forge candidate. For a mechanical candidate use the regenerated checkout and omit `--dispatch`. Verification records the candidate and its results so replay for that commit reuses the same evidence. A different commit, unrelated edit, pending gate, or failed check keeps the job open.

In the clean integration checkout, confirm `HEAD` is still `plan.parents[0]`, then `git merge --ff-only <verification.candidate>`. If the exact verified candidate is already an ancestor of `HEAD`, reuse the completed merge. If the target advanced without it, record the stale plan as a blocker. Close the incoming job, continue the ordinary wave, and include the candidate, both intents, any owner decision, and verification results in the normal Gemini Gauge integration review.
