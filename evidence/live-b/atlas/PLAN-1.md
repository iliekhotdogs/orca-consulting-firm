Gauge plan mode. Write only ~/orca/live-accept-2026-12-05-b/projects/2026-12-05-csv-import/qa/PLAN-1.md. Include this absolute report path as reportPath in worker_done. The path in this dispatch overrides other report paths.

# Work order PLAN — check the board before build

Role: read `~/orca/atlas-reliable-delivery/bots/gauge.json` and follow its prompt.
Mode (Gauge only): plan
Skills: none

## Goal and scope
Check `~/orca/live-accept-2026-12-05-a/projects/2026-12-05-csv-import/BRIEF.md` and `~/orca/live-accept-2026-12-05-a/projects/2026-12-05-csv-import/FISHBONE.json` before any job starts. Look for missing jobs, wrong dependencies, unverifiable checks, or AC not covered. FB-05 is a release job and must stay pending; that is intended.

## Outputs
- Write only the report path given in the dispatch: a verdict (`PLAN OK` or `PLAN CHANGES`), then blocking findings (job ID + fix), then at most 3 nits.

Do not edit the board. Do not push, open PRs, or start other workers.
