# Work order FB-02 — Fix quantity labels with a regression test

Role: read `bots/forge.yaml` and follow its prompt.
Skills: Required `tdd`

Confirm `tdd` in the current runtime's advertised skills or a verified runtime-visible skill directory. Load it before doing the job. If it is unavailable, stop before implementation and report `Missing required skill: tdd` to Atlas.

## Goal and scope

Create the disposable fixture `artifacts/quantity.py` from this baseline:

```python
def label(count):
    return f"{count} items"
```

Exercise the approved public test seam `quantity.label(count)` with `unittest`. Show the wrong singular output in a failing test before correcting the function.

## Acceptance criteria

- AC-03: `label(1)` returns `1 item` and `label(2)` returns `2 items`.

## Outputs

- Project directory: `projects/skill-routing-live`.
- `artifacts/quantity.py`, `artifacts/test_quantity.py`, `handoffs/HANDOFF-FB-02.md`, and `verification/evidence/FB-02.md`.

## Check

Run `python3 -m unittest discover -s projects/skill-routing-live/artifacts -p test_quantity.py` before and after the fix. Verify both acceptance values in the final suite. In the evidence, record the runtime's source for `tdd`, the skill file you loaded, and the outputs and exit codes of both runs.

## When done

Write the handoff from `templates/HANDOFF.md` and record `Check:`, `Observed:`, and one `Result: PASS` or `Result: FAIL` line in the evidence. Commit your outputs if in an isolated worktree. Report with `worker_done`.
