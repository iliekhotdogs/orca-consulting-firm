# Architecture — Orca Consulting Firm v5

Normative rules live in **[`RULES.md`](RULES.md)**.

## Module Map
- `bin/atlas` — CLI entry point (`doctor`, `init`, `projects`, `status`, `reconcile`, `fishbone`, `bots`, `dispatch`, `metrics`, `bench`, `verify-handoff`, `verify-approval`, `check-ci`, `run`, optional `intake`).
- `bin/atlas_bots.py` — Zero-dependency YAML/TOML parser, `bots/*.yaml` linter, `bots/INDEX.md` generator, and scoped Orca terminal launch builder.
- `bin/atlas_fishbone.py` — Fishbone DAG loader, `fishbone lint` (size limits, tool compatibility, critical path/width), verification receipts, and outcome proof.
- `bin/atlas_io.py` — `flock` + temp-file + `os.replace` atomic JSON and JSONL I/O.
- `bin/atlas_metrics.py` — `<workspace>/.atlas/metrics.jsonl` logger and median/p90 aggregator.
- `bin/atlas_bench.py` — `atlas bench --mode firm|plain` runner against `bench/`.
- `bin/atlas_intake.py` — Optional intake queue and read-only GitHub connector (loaded only when `[intake] enabled = true` in `atlas.toml`).

## Scoped Launch Topology (Orca 1.4.284)
Because `orca orchestration worker-start` does not accept per-worker tool/MCP/prompt flags, `atlas dispatch` scopes the agent CLI inside an Orca terminal and attaches it as a supervised worker:
1. `atlas dispatch` emits `.atlas/gen/<bot>.{mcp.json,settings.json,prompt.md}` and logs the context budget.
2. `orca terminal create --worktree <ws> --title "<bot> <job>" --json --command "<scoped CLI>"`
3. `orca terminal wait --terminal <handle> --for tui-idle --json` (fails fast on `agent-trust-workspace`).
4. `orca orchestration worker-start --environment local --task <task> --run <run> --terminal <handle> --json`
5. After `atlas fishbone close` verifies outputs, `atlas dispatch --release-terminal <handle>` closes the terminal.
