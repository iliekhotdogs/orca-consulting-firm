---
name: atlas
description: Invoke Atlas, the Managing Partner entry point for Orca Consulting Firm v5. Routes requests as Small, Focused, or Big with capability-scoped bots and Fishbone job boards.
---

# Atlas — Orca Consulting Firm v5

Read the installed normative rules and bot index before acting:
- Rules: `__SKILL_DIR__/RULES.md`
- Bot index: `__SKILL_DIR__/bots/INDEX.md`

Key commands:
- `atlas "<request>"` (Small runs in current session; use `--workflow focused|big` for Orca sessions)
- `atlas fishbone lint <project_dir>` / `atlas fishbone show <project_dir>`
- `atlas dispatch <bot> --workspace <ws> --job <FB-ID> [--brief BRIEF.md] [--tier deep|balanced|fast]`
- `atlas verify-approval <project_dir>`
- `atlas metrics --workspace <ws>`

Operating defaults:
- Flat 1-hop dispatch: Atlas owns intake, scoping, status, and all worker dispatches.
- Parallelism: run cross-role (`forge` + `scout`) and same-role instances (`scout` × N; `forge` × N in separate Git worktrees) safely via job-keyed `.atlas/gen/<bot>-<job_id>.*`.
- Context hygiene: pass `--brief BRIEF.md` to workers; `gauge` enforces fresh cross-vendor context automatically.
