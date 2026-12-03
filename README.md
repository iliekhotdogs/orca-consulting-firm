# Orca Consulting Firm (v4)

A **runnable Orca workflow** where **Atlas** takes requests from intake through verified completion, resumes interrupted work in a fresh session, and routes each request as **Small** or **Big**. Built on Orca’s native `agent launch` and `orchestration` runtime (verified on **Orca `1.4.284`**).

## Workflow Overview

```mermaid
flowchart LR
    U["User Request or Intake Queue\n(atlas goal | atlas intake submit)"] --> A["Atlas Router\n(reads BRIEF.md | Small vs Big)"]
    R["Fresh-Session Resume\n(atlas reconcile | idempotent)"] -.-> A

    subgraph SMALL["Small Route - bounded and reversible (no grilling, PRD, or Helm)"]
        direction LR
        S1["Direct or 1 Specialist\n(bounded edit or fix)"] --> S2["Focused Check and Sync\n(update BRIEF.md)"]
    end

    subgraph BIG["Big Route - decisions, dependencies, or high-stakes deliverables"]
        direction LR
        B1["Document-Aware Discovery\n(1 question + trade-off | 5-part Summary | AC-01..N)"] --> B2["Helm - Parallel Slices\n(Orca DAG | exclusive files)"]
        B2 --> G1{"atlas verify-handoff\n(outputs exist + checks pass?)"}
        G1 -- "INCOMPLETE" --> B2
        G1 -- "VERIFIED" --> B3["Integrate into FINAL_DELIVERABLE/"]
        B3 --> B4["Gauge + optional Vex\n(Spec + Quality | SHA-256 manifest)"]
        B4 -- "F-01 defect loop\n(cap: 3 focused / 4 coord)" --> B2
        B4 --> G2{"atlas verify-approval\n+ atlas check-ci"}
    end

    A -- "Small" --> S1
    S1 -. "scope grows" .-> B1
    A -- "Big" --> B1

    S2 --> D["Verified Delivery\n(evidence links | merge or deploy needs user auth)"]
    G2 -- "VALID + CI_PASSED" --> D
```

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
python3 -m unittest tests/test_v4_regressions.py -v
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
