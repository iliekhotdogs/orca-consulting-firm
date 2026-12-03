# Fishbone plans for Big projects

A Fishbone plan names the project outcome, the check that demonstrates it, and the jobs that deliver it. The project brief remains the source for acceptance criteria and decisions. Orca records worker attempts. The Fishbone derives job readiness from verified evidence.

## Cut the plan

1. After discovery, fill in the five-part Execution Summary in `BRIEF.md`. List the ordered outcomes, owners, PRD, proof, and decisions. Copy [the example](../templates/FISHBONE.json) into the project as `FISHBONE.json` and replace its contents with the project's own job plan. On promotion from Small or when adopting the board on an existing Big project, add ``- **Execution Plan:** `FISHBONE.json``` to `BRIEF.md` when the plan is in scope.
2. Give each job one independently verifiable outcome. Record its stable `FB-01`-style ID, title, owner, acceptance IDs from the brief, project-local output files under `artifacts/` or `FINAL_DELIVERABLE/`, and a completion check. Assign exclusive output ownership. Put a shared decision or interface in an early job if multiple jobs depend on it. A decision job produces a written decision. Use `waiting_on` for a concrete blocker such as a user decision, missing input, or required access. Remove it when resolved and record the resolution in the brief.
3. In `needs`, map each prerequisite ID to what this job consumes from it. Leave independent jobs free to proceed. Put project integration in a job when it has its own outputs or checks. Have a fresh reviewer inspect high-risk plans before dispatch for missing criteria, unsafe assumptions, dependencies, and fuzzy checks.
4. Run `atlas fishbone show <project-dir>`. Finish planning once it shows a valid plan with full acceptance coverage, unique output ownership, no dependency cycles, and a first eligible job or a named blocker.

## Run one job at a time

1. Run `atlas fishbone ready <project-dir> FB-01` immediately before starting a job. Use the board's recommended job by default. Helm may schedule independent jobs in parallel if their work orders also have disjoint writes. Confirm a prior attempt is settled before a retry. Use the exact Fishbone ID as the Orca task title and log the Orca task/dispatch IDs in the brief.
2. Put subtasks and commands in the job's work order. Give the worker prerequisite artifacts, acceptance IDs, and explicit write ownership. Save its handoff as `handoffs/HANDOFF-FB-01.md` with `Workstream / Task ID` set to `FB-01`. Atlas uses the same handoff when working directly.
3. Atlas or Helm checks candidate outputs against the work order and replays the job check. Write `verification/evidence/FB-01.md` with a `Check:` line describing the command or inspection, an `Observed:` line describing the measured result, and `Result: PASS` on its own line only after passing. Include a timestamp or run ID for the replay and link supporting logs where appropriate. For a decision job, verify the record contains the decision and its source.
4. Run `atlas fishbone close <project-dir> FB-01`. Success records a receipt for the job definition, applicable criteria, prerequisite proofs, handoff, evidence, and planned outputs. The CLI checks these files and records their fingerprints. Atlas or Helm is responsible for actually running the check and interpreting the result.

## Resume and deliver

- Run `atlas reconcile <project-dir>` for live attempt status and the next job. Use `atlas fishbone show <project-dir>` for the board and dependency proof without querying Orca. Reuse jobs marked `VERIFIED`. For `STALE`, inspect what changed and replay the check before closing it again. A changed prerequisite blocks dependents until verified. If its fingerprint changes, dependents must refresh their evidence too.
- Record scope changes in the brief and update the board in the same change. Keep job IDs stable. If you need to change a completed job, keep its ID and reverify the affected chain. For an existing project you adopt into the Fishbone, replay relevant checks before closing any imported job.
- When all jobs are verified, run the outcome check on the integrated candidate. Save `Check:`, `Observed:`, and `Result: PASS` in `verification/evidence/FISHBONE-OUTCOME.md`, then run `atlas fishbone finish <project-dir>`. Give Gauge the receipt digest and ask it to replay the check. For approval, Gauge records the digest under `Outcome Receipt SHA-256` in its package review. `atlas verify-approval` requires the current outcome receipt, all job receipts, and the matching Gauge report. Required CI and user authorization still control any merge or deploy.
- Small requests and historical projects without a Fishbone keep their usual workflow. A Small edit that changes an output tracked by an existing Fishbone refreshes the affected evidence before package reapproval.

The planning pattern is adapted from [ToppingOut's project board and scheduling method](https://github.com/kaithoughtarchitect/toppingout/blob/ef7b2c871ec1e137e18fb2e2c070b4660b7c2ad2/METHOD.md#11--the-project-board-an-ishikawa-diagram-of-the-product).
