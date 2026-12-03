# Orca Consulting Firm v5 — Normative Rules (`RULES.md`)

Single normative source of truth. Other docs link here; do not duplicate rule IDs elsewhere.

## 1. Routing & Ceremony Budgets
- **R-01 (Routes):** Route every request as `Small`, `Focused`, or `Big`:
  - `Small`: <= 3 files, no open decision, 1-command check. Runs in Atlas's current session (`0` new Orca sessions, `0` new project files, no intake).
  - `Focused`: 1 bot, 1 deliverable, <= 1 decision. Uses a 1–2 job Fishbone (`<= 3` new files, 1 worker). Gauge runs only if requested or high-risk.
  - `Big`: dependent jobs, open decisions, or high stakes. Uses `BRIEF.md` + `FISHBONE.json` + per-job handoff/evidence + Gauge review.
- **R-02 (Escalation):** Escalating `Small -> Focused -> Big` preserves all completed work and evidence.
- **R-03 (File Budgets):** Budgets live in `atlas.toml` (`Small: 0`, `Focused: 3`, `Big: 4/job + 3/project`, `max_parallel_jobs: 4`). Exceeding a budget prints a warning and logs it in `.atlas/metrics.jsonl`.

## 2. Bot Capability Profiles & Scoped Dispatch
- **R-04 (Capability Profiles & Flat Dispatch):** Active bench bots live in `bots/<name>.yaml` (`<= 15`-line prompt, tier alias mapped in `models.yaml`, default-deny `tools`/`mcp`/`skills`). Only `atlas` holds stateful dispatch tools in the active bench (1-hop delegation); specialists never spawn write-capable workers. Opt-in coordinators/red-teamers (`helm`, `vex`) live in `bots/optional/`.
- **R-05 (Bot Lint):** `atlas bots lint` validates active and optional profiles and fails if any prompt exceeds 15 lines, any tool is unknown, any MCP server is unconfigured, any tier is unmapped, two bots share an identical capability profile, or any active specialist other than `atlas` holds dispatch tools.
- **R-06 (Index First):** Atlas reads `bots/INDEX.md` (1 line per active bot) at startup (total prompt `<= 3K` tokens) and loads a full profile only on dispatch.
- **R-07 (Scoped Launch & Curated Context):** `atlas dispatch` writes atomic, instance-keyed `.atlas/gen/<bot>-<job_id>.{mcp.json,settings.json,prompt.md}` (or random 8-hex suffix when `--job` is omitted), injects `--brief BRIEF.md` for workers while stripping it for `fresh_context: true` reviewers (`gauge`, `vex`), supports per-dispatch `--tier` override, enforces tool/MCP scoping via `orca terminal create --command "<scoped CLI>"`, waits for `tui-idle` (failing fast on `agent-trust-workspace`), attaches via `orca orchestration worker-start --terminal <handle>`, logs context budget, and releases the terminal after verification. Agents without scoping flags record `UNENFORCED: tools,mcp` in their receipt.

## 3. Fishbone Planning & Execution
- **R-08 (Single Plan):** `FISHBONE.json` is the only task plan for Focused/Big work. `BRIEF.md` holds goal, `AC-NN` criteria, decisions, and status only.
- **R-09 (Job Limits):** Enforced by `atlas fishbone lint`: 1 verifiable outcome (no `"and"` in title), 1 bot profile (with all required tools), `<= 3` exclusive outputs, `<= 5` inputs, 1 check (`< 2 min`), `<= 30 min` estimated effort, `<= 2` AC IDs, and `<= 5` jobs per bone (extract larger bones to `FISHBONE-<bone>.json`).
- **R-10 (Cutting & Parallel Instancing):** Open decisions and shared interfaces become early blocking jobs. Split by tool boundary. Assembly into `FINAL_DELIVERABLE/` is its own integration job. Run both cross-role (`forge` + `scout` + `ledger`) and same-role parallel instances (`scout` × N with disjoint `research/*.md`; `forge` × N only with separate Git worktrees, locked interface contract, and disjoint files), capped at `max_parallel_jobs` (`<= 4`) write workers. Re-cut any job that fails its check twice instead of retrying a third time as-is.
- **R-11 (Verified != Exited):** A job closes only via `atlas fishbone close` when its handoff is `COMPLETE`, declared outputs exist and are non-empty, and `verification/evidence/<FB-ID>.md` records `Check:`, `Observed:`, and a single `Result: PASS`.

## 4. Independent Review, Approval & CI Gate
- **R-12 (Verdict & Caps):** Gauge writes `qa/REVIEW-round-N.md` with an exact verdict token in `{APPROVED, CHANGES_REQUIRED, ESCALATE_CIRCUIT_BREAKER}` (any other text parses as `UNKNOWN` and blocks approval). Caps: 3 rounds Focused, 4 rounds Big, or escalate after 2 consecutive identical blockers.
- **R-13 (Package Integrity):** `atlas verify-approval` resolves the authoritative review in numeric round order per package, confines `--package` and manifest paths to `project_dir`, hashes every regular file (including `.git` and `.DS_Store`), skips and reports symlinks, rejects directories in manifests (exit 2), and runs the added-file check on every package including `.` (excluding `qa/`).
- **R-14 (Threat Model — F-10):** Approval files are written by agents in the workspace, so `verify-approval` is a workflow gate that catches accidental drift and cannot stop a compromised bot from forging approval. Gauge's capability profile has no write access outside `qa/`, and that is the only control.
- **R-15 (CI & Merge Gate):** `atlas check-ci` requires an explicit `--candidate`, uses `gh api --paginate`, and checks required status checks from branch protection. Passing CI sets `ready_to_merge: true`, never `merge_authorized: true`. External pushes, merges, and deploys always require explicit user permission.

## 5. Reconciliation, Metrics & Reliability
- **R-16 (Idempotent Resume):** `atlas reconcile` uses exact task/project IDs only, persists `.atlas-reconcile-state.json` atomically under `flock`, keys `--mark-dispatched` by dispatch ID, and clears the retry mark if that retry attempt settles as failed.
- **R-17 (Atomic State & Exit Codes):** All state writes (`queue.json`, `.atlas-reconcile-state.json`, Fishbone receipts, `metrics.jsonl`) use `flock` + temp file + `os.replace`. Missing `orca` or `gh` binaries exit `3` with a clean error.
- **R-18 (Metrics):** Every route appends one JSON line to `<workspace>/.atlas/metrics.jsonl`. Token counts come strictly from Orca worker output when provided, else `null` (never estimated). Optional intake (`atlas_intake`) is off by default in `atlas.toml`.
