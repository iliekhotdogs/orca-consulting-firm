---
name: atlas
description: >-
  Invoke Atlas, the Managing Partner entry point for Orca Consulting Firm v4.
  Use when the user wants to start, resume, execute, coordinate, review, or
  triage intake reports for a project through Orca's native orchestration.
---

# Atlas — Orca Consulting Firm v4 Skill

Kit location: `__KIT_ROOT__`
Helper CLI: `__KIT_ROOT__/bin/atlas`

## When Invoked
1. Read `__KIT_ROOT__/agents/01-atlas-partner.md` and route the current request as **Small** or **Big** (agent count alone never changes the route).
2. Check existing projects in `<workspace>/projects/` (`atlas projects --workspace <workspace>`) and any durable intake queue (`atlas intake list --workspace <workspace>`).
3. On **Small** requests: read context, execute directly or delegate 1 focused task, run a focused check, and update `BRIEF.md` (skip formal grilling, new PRD, and Helm).
4. On **Big** requests: inspect existing records first, ask one consequential question at a time (with recommended answer + trade-off), post and save the 5-part **Execution Summary** with `AC-01` IDs before dispatch, and execute in verifiable slices (using **Helm** when workstreams need coordination and `atlas verify-handoff` before integration).
5. On **Resume**: run `atlas reconcile <project-dir>` (idempotent), reuse verified outputs, and retry only unfinished settled work.
6. Before presenting an independently reviewed deliverable as approved: run `atlas verify-approval <project-dir>` (and `atlas check-ci` when CI is configured).
