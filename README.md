# Orca Consulting Firm (v2)

A 2-tier Partner + Engagement Manager multi-agent consulting firm kit for Orca, built for business and tech engagements (case competitions, hackathons, personal builds, workflow design, and software engineering).

## Structure
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — 2-tier Partner (`Atlas`) + Engagement Manager (`Helm`) workflow, tiered autonomy rules, file-based handoffs, and the Reviewer-gated completion loop (`Gauge ↔ Helm`).
- [`ROSTER_AND_MODELS.md`](ROSTER_AND_MODELS.md) — Full 14-bot bench with cross-vendor model assignments across Claude Pro, OpenAI, and Gemini Pro.
- `agents/` — Ready-to-paste system prompts for Atlas, Helm, Gauge, Vex, the 7 practice specialists, and Grunts 1–3.
- `templates/` — Standardized `BRIEF.md`, `WORKSTREAMS.md`, `HANDOFF.md`, `STATUS.md`, and `QA-REVIEW.md` templates.
- `firm-memory/` — Standing `correction-log.md` and starter playbooks (`case-competition.md`, `hackathon.md`, `coding-build.md`, `workflow-design.md`).
