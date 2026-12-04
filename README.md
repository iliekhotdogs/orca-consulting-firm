# Orca Consulting Firm v5

Capability-scoped multi-agent workflow kit for [Orca](https://github.com/orca-cli) (`1.4.284+`).

All normative rules live in **[`RULES.md`](RULES.md)**. Bot profiles live in **`bots/*.yaml`** (indexed in **[`bots/INDEX.md`](bots/INDEX.md)**) and model tiers in **[`models.yaml`](models.yaml)**.

## Install & Uninstall

```bash
./install.sh          # refuses to overwrite ~/.local/bin/atlas without --force
./install.sh --force  # overwrite an existing install
./uninstall.sh        # remove ~/.local/bin/atlas and ~/.agents/skills/atlas
```

## Quickstart

```bash
# Verify Orca runtime and bot profiles
atlas doctor
atlas bots lint

# Small route: runs in current session (0 new Orca sessions, 0 files created)
atlas "Fix the typo in README.md" --workspace /path/to/repo

# Focused / Big route: plan with Fishbone, lint, dispatch scoped bots (including parallel same-bot instances), verify
atlas init my-feature --goal "Build feature X" --route Big --ac "AC-01 check" --workspace /path/to/repo
atlas fishbone lint /path/to/repo/projects/2026-12-02-my-feature
atlas dispatch scout --workspace /path/to/repo --job FB-01 --brief /path/to/repo/projects/2026-12-02-my-feature/BRIEF.md --dry-run
atlas dispatch forge --workspace /path/to/repo --job FB-02 --brief /path/to/repo/projects/2026-12-02-my-feature/BRIEF.md --tier deep --dry-run
atlas verify-approval /path/to/repo/projects/2026-12-02-my-feature
atlas metrics --workspace /path/to/repo
```

Opt-in unattended progression is driven by a project coordinator. It can run as a supervised local process or as repeated scheduler-invoked ticks; it does not depend on this chat remaining open.

```bash
atlas coordinate status /path/to/repo/projects/<project-id> --json
atlas coordinate tick /path/to/repo/projects/<project-id>
atlas coordinate watch /path/to/repo/projects/<project-id> --interval 30
```

The project must bind its Fishbone jobs to exact native task IDs and a full Git candidate SHA in `COORDINATOR.json`. Live worker settlement and approval remain separate from local checks. See **[`docs/unattended-progression.md`](docs/unattended-progression.md)** for evidence and gate rules.

## End-to-End AI Workflow

```mermaid
flowchart TD
    U[User Request] --> A[Atlas reads bots/INDEX.md + RULES.md]
    A --> R{Route Request}

    R -->|Small: <=3 files, no open decision, 1 check| S1[Execute in current session]
    S1 --> S2[Run 1-command check]
    S2 --> M[Log metrics to .atlas/metrics.jsonl]
    M --> Done[Report verified result]

    R -->|Focused: 1 bot, 1 deliverable| F1[1-2 job FISHBONE.json + atlas fishbone lint]
    R -->|Big: dependent jobs, open decisions, high stakes| B1[Grill on open decisions -> BRIEF.md + FISHBONE.json]
    B1 --> B2[atlas fishbone lint: check job limits, tools, DAG width]

    F1 --> D[atlas dispatch: scoped CLI in Orca terminal]
    B2 --> D
    D --> D1[orca terminal create --command scoped CLI]
    D1 --> D2[orca terminal wait tui-idle / fail fast on trust prompt]
    D2 --> D3[orca orchestration worker-start --terminal]
    D3 --> W[Scoped Bot executes work order & writes handoff + evidence]
    W --> V{atlas fishbone close}
    V -->|Missing output or failed check| W2{Failed twice?}
    W2 -->|No| D
    W2 -->|Yes| B1
    V -->|Verified receipt| More{More ready jobs?}
    More -->|Yes| D
    More -->|No| Fin[atlas fishbone finish: outcome receipt]

    Fin --> G[Gauge cross-vendor review -> qa/REVIEW-round-N.md]
    G --> VA{atlas verify-approval}
    VA -->|CHANGES_REQUIRED / INVALIDATED| D
    VA -->|ESCALATE_CIRCUIT_BREAKER| Esc[Escalate blocker + evidence to User]
    VA -->|VALID| CI{Required CI?}
    CI -->|Yes| CIC[atlas check-ci --candidate <sha>]
    CIC -->|Pass| M
    CI -->|No| M
```

## Documentation
- **[`RULES.md`](RULES.md)** — Single normative source of truth (routing, budgets, bot scoping, Fishbone limits, approval & threat model, reconciliation, metrics).
- **[`ARCHITECTURE.md`](ARCHITECTURE.md)** — Module map and Orca 1.4.284 terminal-scoping topology.
- **[`PRD.md`](PRD.md)** — v5 product goals and acceptance criteria (`V5-01`–`V5-08`).
- **[`docs/fishbone.md`](docs/fishbone.md)** — Fishbone board schema and CLI usage.
- **[`docs/unattended-progression.md`](docs/unattended-progression.md)** — Evidence boundaries and first-draft scope for durable unattended progression.
