# Work order FB-01 — Correct the ready message

Role: read `bots/forge.yaml` and follow its prompt.
Skills: none

## Goal and scope

Create the disposable fixture `artifacts/ready.py` from the baseline `print("Stauts: ready")` and correct the spelling of `Status`. This is a text-only correction.

## Acceptance criteria

- AC-03: Running the script prints `Status: ready`.

## Outputs

- Project directory: `projects/skill-routing-live`.
- `artifacts/ready.py`, `handoffs/HANDOFF-FB-01.md`, and `verification/evidence/FB-01.md`.

## Check

Run `python3 projects/skill-routing-live/artifacts/ready.py`. In the evidence, record the output and the names of any specialist skills you loaded for the fixture, or `none`.

## When done

Write the handoff from `templates/HANDOFF.md` and record `Check:`, `Observed:`, and one `Result: PASS` or `Result: FAIL` line in the evidence. Commit your outputs if in an isolated worktree. Report with `worker_done`.
