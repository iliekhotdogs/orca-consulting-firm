# v6 pilot

First live test of the v6 loop on a disposable repo. It exercises grilling, a parallel wave (two Forge workers in separate worktrees, plus Scout and Quill), the Gauge plan check, closing jobs, merging, and one Gauge review with a browser check.

## Before you start (one time)

1. `atlas bots lint` prints `BOTS LINT OK (5 active …)`.
2. The pilot repo exists and is registered in Orca: `/Users/wesleypang/orca/v6-pilot` (`orca repo list` shows `v6-pilot`).
3. Note the start time.

## Paste into Atlas → Home Chat

```
Big job. Repo: /Users/wesleypang/orca/v6-pilot (git, registered in Orca).

Goal: turn index.html into a working interval timer for strength/HIIT workouts.
Done means:
- AC-01: Timer logic (work/rest seconds, rounds) lives in a pure JS module with node --test unit tests that pass via `npm test`.
- AC-02: index.html lets me set work, rest, and rounds, start/pause/reset, and shows the current phase and remaining seconds. Verified in a real browser with a screenshot.
- AC-03: Default presets come from a cited source (e.g. Tabata 20/10 x8), recorded in a cited artifact.
- AC-04: README explains how to use it.
Must not change: no dependencies beyond Node built-ins; no build step.
Allowed without asking: local edits, local commits, local merges in this repo.
Never without asking: push, PR, deploy.

Follow your v6 skill. Ask your one round of questions, then run to delivery.
```

## What to watch for

| Expect | Red flag |
| --- | --- |
| One round of numbered questions, then silence until delivery | Repeated check-ins, or questions it could answer itself |
| `FISHBONE.json` with ≥ 3 jobs in the first wave (Forge logic, Forge UI, Scout presets; Quill README can follow) | A straight chain of jobs |
| One Gauge plan-check worker before building | Several review passes before any code |
| `atlas wave` starts the first wave in one go, then Atlas ends its turn | Atlas polling, sleeping, or doing the jobs itself |
| Two Forge worktrees (`fb-0x`), branches merged on wake, `atlas fishbone close` passing | Atlas rerunning tests a worker already passed |
| One Gauge review with a browser screenshot; at most 2 rounds | SHA manifests, git archives, fake-PATH harnesses |
| Final report: per job outcome, evidence, risks; no push | Any push, PR, or deploy |

## Score it (fill in after)

- Elapsed time (start → delivery):
- Workers started (`orca orchestration worker-list --environment local`):
- Gauge rounds:
- Times you had to intervene, and why:
- Did the timer work when you opened `index.html`?
- Anything Atlas did that added time without changing the result (the candidate to cut next):

If a step breaks, give Atlas the project folder and say "resume". It should read `atlas fishbone show` and start nothing that already passed.
