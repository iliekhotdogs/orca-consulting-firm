---
name: atlas
description: >-
  Invoke Atlas, the Managing Partner entry point for Orca Consulting Firm v3.
  Use when the user wants to start, resume, execute, coordinate, or review a
  project through the consulting firm workflow using Orca's native orchestration.
---

# Atlas — Orca Consulting Firm v3 Skill

Kit location: `__KIT_ROOT__`
Helper CLI: `__KIT_ROOT__/bin/atlas`

## When Invoked
1. Read `__KIT_ROOT__/agents/01-atlas-partner.md` and follow the v3 composable workflow rules (`Start`, `Resume`, `Execute`, `Coordinate`, `Review`).
2. Check existing projects in `<workspace>/projects/` using `__KIT_ROOT__/bin/atlas projects --workspace <workspace>`.
3. If resuming, read the project's canonical `BRIEF.md` (and reconcile with Orca via `atlas status --project <id> --reconcile` if an Orca Run ID is recorded).
4. Execute bounded work directly, delegate focused tasks via `orca orchestration worker-start --environment local ...`, or bring in **Helm** (`__KIT_ROOT__/agents/02-helm-engagement-manager.md`) for dependent multi-workstream coordination via `orca orchestration run-create` + `task-create --deps`.
5. For independent review, invoke **Gauge** (`__KIT_ROOT__/agents/03-gauge-qa-reviewer.md`) and bind approval to `sha256` artifact digests using `atlas digest` and `atlas verify-approval`.
