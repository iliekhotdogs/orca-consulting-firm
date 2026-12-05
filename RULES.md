# Orca Consulting Firm v6 — Rules (`RULES.md`)

Single normative source. Short on purpose: keep invariants and checks, cut soft guidance. Other docs link here; do not copy rule IDs elsewhere.

## Route
- **R-01 (Routes):** `Small` (<= 3 files, no open decision, one check): Atlas does it in its own session, with no project files and no workers. `Focused` (one deliverable, <= 1 decision): 1–3 Fishbone jobs, no plan check, one Gauge review only if the change is user-facing or risky. `Big` (dependent jobs, open decisions, or high stakes): full loop below. Escalating keeps all finished work.
- **R-02 (Decisions first):** Before planning Big work, grill the owner on open decisions in one round (the `grilling` skill). Record answers in `BRIEF.md` (goal, `AC-NN` criteria, decisions, status). Anything the owner must decide later becomes an `orca orchestration gate-create` gate on the job that needs it. Everything else proceeds without asking.

## Plan
- **R-03 (Fishbone):** `FISHBONE.json` is the only plan. Each job has one outcome, one owner role, <= 3 outputs under the project dir, one check under 2 minutes, and <= 30 minutes of work. `atlas fishbone lint` enforces this. Shared interfaces and open decisions are the first jobs. Cut wide, not deep: independent bones run in parallel.
- **R-04 (Plan check, Big only):** After the board lints, start one fresh Gauge worker in `plan` mode on `BRIEF.md` and `FISHBONE.json`. Apply its blocking findings, then build. No other pre-build review.

## Execute
- **R-05 (Fresh workers):** Every job runs as a fresh native worker: `orca orchestration worker-start --environment local --agent <agent> --spec-file <work order> --worktree path:<repo>`. For Antigravity, append `--model <id>` using the role's tier in `models.yaml`. The ID includes the effort level. Persistent bot chats are for the owner. Write each `<project>/orders/<FB-ID>.md` from `templates/WORK-ORDER.md` with the role file and paths to curated inputs.
- **R-06 (Parallel):** `atlas wave <project>` starts READY jobs up to the total active concurrency cap (`max 4` active attempts) and records launch intents and dispatch IDs so a re-run never double-starts. Parallel Forge jobs each get their own worktree pinned to `base_sha`. Every other job runs in the repo checkout (`--worktree path:<repo>` selects a checkout and is not a read-only sandbox). Then end the turn. Orca wakes Atlas on `worker_done`; never poll, sleep, or watch. On every wake or restart, run `atlas resume <project>` (which calls `atlas integrate` on completed jobs, then `atlas wave` for newly READY jobs).
- **R-07 (Cross-vendor):** Select Gauge by model vendor (derived from model ID first, then agent), never by agent label alone. Gauge's vendor must differ from every author vendor in its `needs`. If no configured candidate is independent, skip Gauge and create an owner gate instead of running a same-vendor review.

## Verify (once, at the right level)
- **R-08 (Job check):** The worker runs its job check and writes `handoffs/HANDOFF-<FB-ID>.md` (`templates/HANDOFF.md`) and `verification/evidence/<FB-ID>.md` (`Check:`, `Observed:`, a single `Result: PASS`). Atlas runs `atlas fishbone close`, a mechanical check that costs no model turn. Atlas does not rerun a check a worker passed; it reruns only for a gap or contradiction.
- **R-09 (Stuck job):** If a job fails its check twice, Atlas starts one fresh Gauge worker in `diagnose` mode and re-cuts the job from its finding. Never make a third blind retry. A confirmed transient launch failure gets one retry.
- **R-10 (Final review):** Once all jobs are closed and assembled, start one Gauge worker in `review` mode with the brief's AC, the integrated diff or package path, and the job evidence paths. User-facing work includes a browser flow check. Gauge records `- **Candidate:** <40-hex commit>` and an exact verdict token (`APPROVED`, `CHANGES_REQUIRED`, or `ESCALATE_CIRCUIT_BREAKER`). Verify with `atlas approval <project>` so yesterday's verdict cannot approve today's edits. On `CHANGES_REQUIRED`, send the findings to the owning worker (`orca orchestration send --to dispatch:<id>`) and re-review only the delta. Allow at most 2 rounds, then `ESCALATE_CIRCUIT_BREAKER` to the owner with the evidence.
- **R-11 (Proportional proof):** SHA manifests, disposable archives, fake-PATH harnesses, and `atlas verify-approval`/`check-ci` are only for work touching money, security, auth, data loss, or release. They are not used by default.

## Deliver
- **R-12 (Integrate and stop):** Atlas merges worker branches locally, runs the outcome check once, and reports per job: outcome, evidence path, open risks. Then it stops. It never pushes, merges to a remote, opens a PR, or deploys without the owner's explicit OK.
- **R-13 (Resume):** On every wake or restart, run `atlas resume <project>` first. Never infer exit from absence in `worker-list`: retry, integration, and cleanup require positive identity and lifecycle evidence from `worker-show`. Verified or still-running work gets zero new model calls. If a worker was `lost`, inspect `worker-show` before any retry.
- **R-14 (Learn):** At delivery, append at most one reusable lesson to `firm-memory/` only if it would change the next run. Retire instructions that made no observable difference.
