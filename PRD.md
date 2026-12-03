# Product Requirements Document — Orca Consulting Firm v5

Normative operational rules live in **[`RULES.md`](RULES.md)**. This document summarizes v5 goals, architecture shifts, and acceptance criteria.

## 1. Goal
Finish tasks faster at equal or better quality across any task size on an Orca workspace with many bots:
1. **Bots as capability profiles (`bots/*.yaml`)** — each bot loads only the tools, MCP servers, skills, and context its job needs, enforced via scoped agent CLIs inside Orca terminals.
2. **Proportional ceremony** — Small requests execute in the current session with 0 new Orca sessions and 0 extra files. Focused and Big use `FISHBONE.json` as the single task plan.
3. **Measured claims** — every route logs wall time, dispatches, files created, and Orca-reported token counts (or `null`) to `<workspace>/.atlas/metrics.jsonl`, judged against a plain-CLI baseline in `bench/`.

## 2. Non-Goals
- Do not shrink the bench; keep what each bot loads small.
- Do not build a cryptographic approval system (approval is a workflow gate; see `RULES.md` threat model).
- Do not support non-Orca hosts.

## 3. Acceptance Scenarios (`V5-01`–`V5-08`)
- **V5-01 (Small task):** 0 new Orca sessions, 0 files created, median `wall_s` within 1.2x of plain CLI on `bench/`.
- **V5-02 (Tool scoping):** Scoped launch for `scout`/`quill`/`gauge` exposes only profile tools/MCP; `scout` Edit attempt refused by CLI; context budget logged.
- **V5-03 (Atlas context):** Atlas starting prompt `<= 3K` tokens with full bench installed (`bots/INDEX.md`, not full profiles).
- **V5-04 (Big task, Fishbone):** `>= 2` parallel jobs, verified handoffs, outcome check, total files within `atlas.toml` budget.
- **V5-05 (Real defect):** Cross-vendor Gauge review catches historical defects (`>= 3/5`).
- **V5-06 (Gate bugs):** Deterministic regression tests for `F-1`..`F-9` pass (including `NOT APPROVED`, `.git/` file, `.` package, `T-1`/`T-10`, concurrent `intake submit`, path confinement, dispatch-keyed retry clearing, CI `--paginate` + branch protection, missing binary exit 3).
- **V5-07 (Resume):** Mid-job kill -> `atlas reconcile` reuses verified jobs and retries once; 2nd reconcile dispatches nothing; failed retry clears marker and becomes retry-eligible again.
- **V5-08 (Lint & docs):** `atlas bots lint` passes; zero duplicate rule IDs across repo docs.
