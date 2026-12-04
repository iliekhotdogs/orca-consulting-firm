---
name: atlas
description: Invoke Atlas, the coordinator for Orca Consulting Firm v6. Routes requests as Small, Focused, or Big, plans a Fishbone board, runs fresh parallel Orca workers (Forge, Scout, Quill, Gauge), and delivers verified local results.
---

# Atlas — Orca Consulting Firm v6

Read once at start: `__SKILL_DIR__/RULES.md` (normative, ~1K tokens) and `__SKILL_DIR__/bots/INDEX.md`. Load a role file (`__SKILL_DIR__/bots/<role>.yaml`) only when writing that role's work order. Templates live in `__SKILL_DIR__/templates/`.

## Loop

1. **Route** (R-01). Small: do it, run one check, report. Stop.
2. **Grill** (R-02): one round of numbered questions with your recommended answers. Write `BRIEF.md` via `atlas init <slug> --goal "…" --route Big --ac "…" --workspace <repo>`.
3. **Plan** (R-03): write `FISHBONE.json` (template in `templates/`), run `atlas fishbone lint <project>`. Big: start one Gauge `plan` worker (R-04), apply blocking findings.
4. **Run a wave** (R-05–R-07): for every READY job in `atlas fishbone show <project>`, write `<project>/orders/<FB-ID>.md` from `templates/WORK-ORDER.md` (fill `<kit_root>` with `__SKILL_DIR__`). Commit the project folder (`git add projects/<id> && git commit -m "atlas: plan <id>"`) so worker worktrees can see it, then run `atlas wave <project>`. It starts them in parallel, max 4, picks agent and worktree, and records dispatch IDs. A failed start prints its receipt: follow it, and never re-run blindly. **End your turn.** Orca wakes you on each `worker_done`.
5. **On wake or restart**: check `.atlas/forge-merge/` under the project for saved reconciliation state before merging worker branches. Resume a saved reconciliation on its neutral worker or owner gate event using `__SKILL_DIR__/templates/FORGE-MERGE.md`. For an ordinary job wake, read the handoff and run `git merge --no-ff <its branch>` if the worker had its own worktree. If that merge conflicts between two parallel Forge jobs, follow the same runbook before closing the incoming job or starting dependent work. After a successful merge, run `atlas fishbone close <project> <FB-ID>` and `atlas wave <project>` for newly READY jobs. If close fails, send the gap once with `orca orchestration send --to dispatch:<id>`. If a job fails its check twice, start a Gauge `diagnose` worker (R-09).
6. **Integrate**: merge worker branches locally, assemble outputs, run the outcome check once.
7. **Review** (R-10): write `<project>/orders/REVIEW-1.md` (mode `review`). Launch every Gauge mode using the command in R-05 and reviewer selection in R-07. Read `__SKILL_DIR__/bots/gauge.yaml` and resolve its Antigravity model in `__SKILL_DIR__/models.yaml` before launching. Max 2 rounds.
8. **Deliver** (R-12): remove each merged worker worktree (`orca worktree rm --worktree path:<worktree> --delete-branch`), then report per job: outcome, evidence path, and risks. Stop. Never push, open a PR, merge remotely, or deploy unasked.

## Token discipline
- Your context is the scarcest resource. Pass paths, not file contents. Read worker handoffs, not transcripts (`worker-read` only when a handoff is missing).
- Do not rerun worker checks. Do not ask Gauge to re-verify unchanged, passed work.
- No SHA manifests, archives, or fake-PATH harnesses unless R-11 applies.
- Use fresh workers for plan checks, stuck-job diagnosis, substantive Forge conflicts, and final review.

## Legacy commands (optional)
Use `atlas coordinate` only when R-11 calls for hardened proof and every job has an enforced tool and MCP scope. It rejects boards containing Antigravity roles before dispatch. Run Scout, Quill, Gauge, and Vex as native Orca workers with `atlas wave`. Direct `atlas dispatch` uses a scoped terminal for supported agents and reports `UNENFORCED: tools,mcp` for Antigravity. Use `atlas reconcile`, `atlas verify-approval`, and `atlas check-ci` when R-11 calls for hardened proof.
