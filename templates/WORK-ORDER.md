# Work order <FB-ID> — <one-line outcome>

Role: read `<kit_root>/bots/<role>.yaml` and follow its prompt. Use the skills it lists when they fit.
Mode (Gauge only): plan | diagnose | review

## Goal and scope
<2–4 lines: what changes and why. What must not change.>

## Acceptance criteria
- AC-NN: <observable outcome copied from BRIEF.md>

## Inputs (read these, nothing else unless needed)
- <absolute path or repo-relative path> — <why>

## Outputs
- Project dir, relative to the repo root: `projects/<YYYY-MM-DD-slug>`. Write the handoff, evidence, and outputs there inside your own checkout.
- Declared outputs (project-relative): `<artifacts/…>`
- Code jobs: write `artifacts/<FB-ID>.md` with the files changed. If you are in your own worktree, commit everything, including the project files, on your branch. Atlas merges it.

## Check
`<one command or one observable step, < 2 min>`

## When done
1. Write `projects/<slug>/handoffs/HANDOFF-<FB-ID>.md` from `<kit_root>/templates/HANDOFF.md`.
2. Write `projects/<slug>/verification/evidence/<FB-ID>.md` with `Check:`, `Observed:`, and `Result: PASS` (or `FAIL`).
3. Report with `worker_done`. If blocked on a decision, use `orca orchestration ask` instead of guessing.

Do not push, open PRs, or start other workers.
