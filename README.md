# Orca Consulting Firm (v3)

A **runnable Orca workflow** where **Atlas** is the single entry point for starting, resuming, executing, coordinating, and reviewing projects. Built on Orca’s native `agent launch` and `orchestration` runtime (verified on **Orca `1.4.284`**).

## Quick Setup (Reproducible on Any Supported Orca Host)

### Prerequisites
- **Orca `1.4.x`** installed (`orca --version`) and running (`orca status --json` reports `runtime.state: "ready"`).
- **Python `3.9+`** (standard library only; zero pip dependencies).
- At least one signed-in Orca agent CLI (e.g., `claude`, `codex`, or `antigravity`; verify via `orca account list --json`).

### 1. Install
```bash
git clone https://github.com/iliekhotdogs/orca-consulting-firm.git
cd orca-consulting-firm
./install.sh
```
This links `~/.local/bin/atlas`, installs the `atlas` skill into `~/.agents/skills/atlas/SKILL.md`, and runs `atlas doctor` to verify Orca runtime connectivity.

> **Note on Workspace Registration:** If you launch Atlas in a brand-new folder, ensure the folder exists on disk (and if Orca requires a registered workspace, pass `--worktree path:<dir>` or add it once in Orca). `bin/atlas` passes `--worktree path:<workspace>` automatically.

### 2. Launch Atlas With a Natural-Language Request
```bash
# Start a new project interactively in Orca
atlas "Build me a small tool to compare hackathon ideas." --workspace /path/to/workspace --agent claude

# Resume the same project in a fresh session
atlas "Pick up the hackathon tool." --workspace /path/to/workspace --agent claude

# Run Atlas as a supervised Orca orchestration worker (returns runId / taskId / dispatchId)
atlas "Fix the scoring formula." --workspace /path/to/workspace --mode worker --agent claude
```

### 3. Project State, Reconciliation & Approval Verification Helpers
```bash
atlas doctor                                          # Verify Orca CLI + runtime readiness
atlas projects --workspace /path/to/workspace         # List active & legacy v2 projects
atlas status --workspace /path/to/workspace --reconcile  # Reconcile BRIEF.md with live Orca runs/workers
atlas digest FINAL_DELIVERABLE --base-dir <proj-dir>  # Compute sha256 artifact digests
atlas verify-approval <proj-dir>                      # Check if deliverables still match Gauge's APPROVED digests
```

### Manual Steps (When Applicable)
- **First-time agent sign-in:** Sign into `claude`, `codex`, or `antigravity` in Orca before running `atlas`.
- **Consequential decisions & external/destructive actions:** Atlas pauses for explicit user approval before deploying, pushing to external remotes, or making irreversible changes.

---

## Repository Structure
- [`PRD.md`](PRD.md) — Product Requirements Document for Orca Consulting Firm v3 (`FR-1` through `FR-6` & 5 Release Acceptance Tests).
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Composable v3 architecture mapped to Orca `1.4.284` commands, recovery rules, and legacy v2 compatibility.
- [`bin/atlas`](bin/atlas) & [`install.sh`](install.sh) — Installable Orca entry point and state/digest/reconciliation helper CLI.
- [`skills/atlas/SKILL.md`](skills/atlas/SKILL.md) — Installable Orca skill for invoking Atlas directly inside any Orca chat.
- [`ROSTER_AND_MODELS.md`](ROSTER_AND_MODELS.md) — 14-bot specialist bench and cross-vendor model matrix.
- `agents/` — System prompts wired to real Orca `1.4.284` orchestration commands (`Atlas`, `Helm`, `Gauge`, `Vex`, 7 specialists, `Grunt 1–3`).
- `templates/` — Canonical `BRIEF.md` (with Task State & Orca IDs), `WORKSTREAMS.md`, `HANDOFF.md`, `STATUS.md`, and digest-bound `QA-REVIEW.md`.
- `firm-memory/` — `correction-log.md` and starter playbooks (`case-competition.md`, `hackathon.md`, `coding-build.md`, `workflow-design.md`).
- `release-evidence/` — Live Orca `1.4.284` acceptance test artifacts, run/dispatch IDs, and verification outputs.
