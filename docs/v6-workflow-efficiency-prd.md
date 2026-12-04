# PRD for Atlas v6 workflow efficiency

- **Status** Draft for review
- **Owner** Atlas
- **Baseline** Atlas v6 with native Orca workers, Fishbone, Codex, and Antigravity Gemini

## Goal

An approved Focused or Big project should reach a verified local deliverable with fewer owner interventions and less model context. The first release proves recovery after an Atlas restart, tests whether RTK reduces terminal output without weakening diagnosis, and gives workers only the specialist skills they need. It also defines how Atlas handles a conflict between parallel Forge changes.

Atlas v6 already dispatches ready Fishbone jobs in waves, wakes on worker completion, and verifies handoffs before advancing. The problem to solve is whether those steps still work when the coordinator restarts, and whether the work orders and terminal output are larger than the job requires.

## User experience

The owner approves a brief and its decision gates. Atlas starts eligible work, resumes from recorded project state after a restart, and delivers the verified local result. Routine progress requires no owner response. Atlas asks the owner when a product decision or explicit authorization is required and includes the specific decision and the work it affects. An unresolved worker identity or missing evidence stays visible as a blocker.

Small requests keep their existing single-session route. Fishbone remains the project plan, native Orca dispatches identify the workers, handoffs carry evidence, and Gauge retains independent cross-vendor review. Pushes, PR creation, remote merges, and deployments require explicit owner authorization.

## Requirements and acceptance criteria

### AC-01 — Resume a native Orca wave after restart

Start a disposable project with two independent jobs and one dependent job. Verify and close one independent job, then restart Atlas while the other is still running. In a fresh session, Atlas reads Fishbone and Orca receipts, reuses the closed job’s evidence, and recognizes the existing running dispatch. Let the second job complete and record that Atlas wakes, closes it, and starts the newly eligible job once. Reprocess the same completion and confirm that it causes zero additional worker starts. Finish with the expected local outcome check and delivery report.

Pass requires zero duplicate starts, zero reruns of verified work, and zero routine owner nudges. Record wake times, native dispatch IDs, evidence paths, and the final outcome. Exercise an ambiguous dispatch lookup separately and verify that it records a blocker without launching a duplicate. A scripted fixture can cover error cases, while acceptance of the restart scenario requires a live Orca run.

### AC-02 — Pilot RTK on verbose Forge commands

Use RTK as an explicit wrapper for representative verbose test and build commands in a disposable workspace. Run the same commands against the same checkout both ways, including a passing test suite, a deliberately failing test, and a representative build. Compare exit codes and the output delivered to the worker. A worker must be able to identify the failing test and retrieve the full diagnostic output. The direct command remains available if RTK is missing or its summary is insufficient.

The proposed adoption threshold is at least **25% less combined terminal output** on the pilot corpus, measured in bytes, with equivalent exit codes and actionable diagnostics available for every failure. Report command-output token estimates separately if available. RTK stays opt-in until the pilot passes. Global hooks and provider proxying are outside this pilot.

### AC-03 — Route specialist skills in work orders

Use the role’s advertised catalog and the job’s required operation to select the smallest sufficient set of skills. A routine bug fix can have zero additional specialist skills. A job that needs a specific specialist workflow gets the relevant skill by name or path. Honor required repo guidance and explicitly requested skills. A missing required skill produces an explicit dependency issue. An optional unavailable skill is omitted.

Pass requires two example orders, one routine and one specialist, with only their relevant skill references. Role routing picks from the catalog without a separate model call. Review the rendered order and actual worker behavior on the relevant runtime. Work-order selection guides context loading and carries no claim of tool or MCP isolation on native Antigravity.

### AC-04 — Reconcile a parallel Forge conflict

When overlapping Forge worktrees produce a substantive local merge conflict, give a neutral worker a narrowly scoped task using both handoffs, both branch diffs, affected paths, and the integration check. First use the ordinary merge path for clean merges and the existing repo procedure for mechanical conflicts. If the two changes require an unresolved product tradeoff, record the alternatives and ask one focused owner question through Orca.

Pass requires a disposable scenario where two branches conflict but their approved requirements can coexist. The reconciled candidate passes both branch-specific checks and the integration check, preserves both intents, and has no unrelated edits. Also exercise a clean merge, which starts zero reconciliation workers, and a conflicting product decision, which reaches the owner with enough context to decide. Gauge reviews the integrated candidate through the existing review path.

## Rollout and measurement

1. **Prove recovery first.** Run the live restart scenario and address any gaps in the existing wake, receipt, or integration path before adding more automation.
2. **Run the efficiency pilots independently.** Compare RTK and normal command output on identical inputs. Try skill routing on routine and specialist work orders. Keep each change independently reversible.
3. **Validate conflict handling.** Exercise the reconciliation path in a disposable worktree. Add it to the normal workflow only after the conflict, clean merge, and owner decision scenarios pass.

Use the current v6 workflow as the baseline. Where feasible, use equivalent inputs, model tiers, and acceptance checks. Record wall time, worker and review starts, owner prompts, duplicate dispatches, rerun checks, work-order size, terminal output size, and acceptance outcomes. Report Orca token counts separately by runtime when available and mark missing counts as unavailable. Terminal output size is a proxy, and the RTK trial alone cannot establish total token savings. Report sample sizes and raw results alongside any comparison.

## Release decision and rollback

Accept each improvement independently. Recovery and conflict handling must preserve verified outcomes and owner authority. Keep RTK optional if the trial fails its reduction or diagnosis threshold. Revert the work-order template change if it introduces extra prompting or causes workers to miss required skills. Disable the reconciliation path if it changes unrelated code or loses either branch’s approved behavior.

TokenEconomizer, a second orchestration runtime, changes to model assignments, and organization-wide plugin installation are outside this release.

## References

- [Atlas v6 workflow](../README.md) and [operating rules](../RULES.md)
- [RTK documentation](https://github.com/rtk-ai/rtk)
- [Skill Router](https://github.com/iliekhotdogs/ai-plugins/blob/f825787838e75e1b88987f4a79651dd2c844a9ef/skills/skill-router/SKILL.md)
- [Merge Reconciler](https://github.com/iliekhotdogs/ai-plugins/blob/f825787838e75e1b88987f4a79651dd2c844a9ef/skills/merge-reconciler/SKILL.md)
