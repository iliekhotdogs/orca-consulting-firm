# Orca Consulting Firm (v4)

A **runnable Orca workflow** where **Atlas** takes requests from intake through verified completion, resumes interrupted work in a fresh session, and routes each request as **Small** or **Big**. Built on Orca’s native `agent launch` and `orchestration` runtime (verified on **Orca `1.4.284`**).

## Quick Setup (Reproducible on Any Supported Orca Host)

### Prerequisites
- **Orca `1.4.x`** installed (`orca --version`) and running (`orca status --json` reports `runtime.state: "ready"`).
- **Python `3.9+`** (standard library only; zero pip dependencies).
- At least one signed-in Orca agent CLI (`claude`, `codex`, or `antigravity`; verify via `orca account list --json`).
- *(Optional)* `gh` CLI authenticated for the read-only GitHub Issues intake connector or live GitHub CI check-run queries.

### 1. Install
```bash
git clone https://github.com/iliekhotdogs/orca-consulting-firm.git
cd orca-consulting-firm
./install.sh
```
This links `~/.local/bin/atlas`, installs the `atlas` skill into `~/.agents/skills/atlas/SKILL.md`, and runs `atlas doctor`.

### 2. Launch Atlas With a Natural-Language Request
```bash
# Interactive Orca launch (Atlas routes Small vs Big automatically)
atlas "Fix the typo in the leaderboard header." --workspace /path/to/workspace --agent claude

# Supervised Orca orchestration worker (returns runId / taskId / dispatchId)
atlas "Build the import flow and results screen in parallel." --workspace /path/to/workspace --mode worker --agent claude
```

### 3. v4 CLI Helpers (State, Handoffs, Approval, CI Gate & Durable Intake)
```bash
# Diagnostics & project discovery
atlas doctor
atlas projects --workspace /path/to/workspace
atlas status --workspace /path/to/workspace --reconcile

# Idempotent reconciliation & slice handoff verification
atlas reconcile <project-dir> --json
atlas verify-handoff <project-dir> handoffs/HANDOFF-01-forge.md --json

# Big-project plan, dispatch check, and evidence-backed job closure
atlas fishbone show <project-dir>
atlas fishbone ready <project-dir> FB-01
atlas fishbone close <project-dir> FB-01
atlas fishbone finish <project-dir>

# Enforceable package-scoped delivery approval & candidate-bound CI gate
atlas digest FINAL_DELIVERABLE --base-dir <project-dir> --json
atlas verify-approval <project-dir> --package FINAL_DELIVERABLE --json
atlas verify-approval <project-dir> --ci-status-file ci.json --candidate-sha <sha> --json
atlas check-ci --ci-status-file ci.json --candidate <sha> --json

# Durable Grok Bot–style intake queue
atlas intake submit --workspace <ws> --project <id> --source user-cli --source-id SRC-1 --symptom "..."
atlas intake list --workspace <ws> --json
atlas intake triage RPT-0001 --workspace <ws> --status ready --route small --owner Atlas --task-id T-1
atlas intake close RPT-0001 --workspace <ws> --evidence <path> --checks "recipe PASS"
atlas intake sync-github --workspace <ws> --repo owner/repo --project <id>   # read-only connector
```

### 4. Run Deterministic Regression Tests
```bash
python3 -m unittest discover -s tests -v
```

### Big projects use a Fishbone plan

After discovery, Atlas breaks the project into jobs that each produce something verifiable. Each job says what it delivers, what it needs, who owns it, and which acceptance criteria it satisfies. The board shows which job can start next and why the rest are blocked. See the [runbook](docs/fishbone.md) and [example plan](templates/FISHBONE.json).

```mermaid
flowchart LR
    Rules["FB-01 · Set scoring rules"] --> Ranking["FB-02 · Rank sample"]
    Guide["FB-03 · Write walkthrough"] --> Package["FB-04 · Assemble package"]
    Ranking --> Package
    Package --> Proof["Replay outcome check → Gauge review"]
```

### Optional Hydrogen Subagents
If Hydrogen subagents (or lightweight lower-cost subagent models) are available in your environment, Atlas/Helm may delegate bounded mechanical tasks (inventorying files, collecting command output, checking links) to them. Atlas, Helm, and Gauge retain all decision-making responsibilities; Hydrogen is optional at runtime.

---

## Repository Structure
- [`PRD.md`](PRD.md) — Orca Consulting Firm v4 Product Requirements Document (§1–§8).
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — v4 Operating Manual: Small/Big routing, Execution Summary, slice handoff verification, replayable verification, enforceable approval, CI gate, and durable intake.
- [`bin/atlas`](bin/atlas) & [`install.sh`](install.sh) — Installable Atlas entry point and v4 state/handoff/approval/CI/intake CLI.
- [`tests/test_v4_regressions.py`](tests/test_v4_regressions.py) — Deterministic regression suite covering V4-03, V4-05, V4-06, V4-07, and V4-08.
- [`skills/atlas/SKILL.md`](skills/atlas/SKILL.md) — Installable Orca skill for invoking Atlas inside any Orca chat.
- [`ROSTER_AND_MODELS.md`](ROSTER_AND_MODELS.md) — 14-bot specialist bench and cross-vendor model matrix.
- `agents/` — v4 system prompts for `Atlas`, `Helm`, `Gauge`, `Vex`, 7 specialists, and `Grunt 1–3`.
- `templates/` — `BRIEF.md`, `WORKSTREAMS.md`, `HANDOFF.md`, `QA-REVIEW.md`, `VERIFICATION-RECIPE.md`, `STATUS.md`.
- `examples/` — Worked examples (`worked-example-v4.md` and historical `worked-example-v3.md`).
- `release-evidence/` — Historical `v3-live-acceptance/` (preserved untouched) and `v4-live-acceptance/` (live Orca v4 acceptance report & artifacts).
