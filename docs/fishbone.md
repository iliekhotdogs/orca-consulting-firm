# Fishbone Board (`FISHBONE.json`)

See **[`RULES.md`](../RULES.md)** for job size limits and cutting rules.

## Commands
- `atlas fishbone lint <project_dir>` — Enforce job limits, tool boundaries, acyclicity, and exclusive outputs.
- `atlas fishbone show <project_dir>` — Show job statuses (`READY`, `BLOCKED`, `VERIFIED`, `STALE`), critical path, and parallelism width.
- `atlas fishbone ready <project_dir> <FB-ID>` — Gate dispatch against prerequisites and live Orca attempts.
- `atlas fishbone close <project_dir> <FB-ID>` — Close an Atlas-owned job or integrate its recorded native worker attempt. Verify `handoffs/HANDOFF-<FB-ID>.md`, declared outputs, and `verification/evidence/<FB-ID>.md` (`Check:`, `Observed:`, `Result: PASS`), then write an atomic receipt under `.atlas-fishbone/`.
- `atlas fishbone finish <project_dir>` — Record the outcome against the committed candidate, verified jobs, `FINAL_DELIVERABLE/`, and `verification/evidence/FISHBONE-OUTCOME.md`. For required final review, use `atlas review` followed by `atlas approval`.
