# Orca Consulting Firm (v3)

A composable multi-agent consulting firm kit for Orca where **Atlas** is the single entry point for starting, resuming, executing, coordinating, and reviewing projects. One project can scale fluidly across quick fixes, focused specialist tasks, and multi-workstream builds—without fixed tiers, repeated intake, or lost context.

## Structure
- [`PRD.md`](PRD.md) — Standalone product specification for Orca Consulting Firm v3 (goals, non-goals, scenarios, requirements, acceptance criteria).
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Composable v3 operating model (`Start`, `Resume`, `Execute`, `Coordinate`, `Review`), single durable project record (`BRIEF.md`), consequence-based approval gates, and version-bound QA rechecks.
- [`ROSTER_AND_MODELS.md`](ROSTER_AND_MODELS.md) — Full 14-bot bench with cross-vendor model assignments across Claude Pro, OpenAI, and Gemini Pro.
- `agents/` — Ready-to-paste system prompts for Atlas, Helm, Gauge, Vex, the 7 practice specialists, and Grunts 1–3.
- `templates/` — Standardized `BRIEF.md` (canonical project state), plus proportional `WORKSTREAMS.md`, `HANDOFF.md`, `STATUS.md`, and `QA-REVIEW.md` templates.
- `firm-memory/` — Standing `correction-log.md` and starter playbooks (`case-competition.md`, `hackathon.md`, `coding-build.md`, `workflow-design.md`).
- [`examples/worked-example-v3.md`](examples/worked-example-v3.md) — End-to-end worked example tracing a single project through all five v3 acceptance criteria.
