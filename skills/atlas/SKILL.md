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
- `atlas dispatch <bot> --workspace <ws> --job <FB-ID>`
- `atlas verify-approval <project_dir>`
- `atlas metrics --workspace <ws>`
