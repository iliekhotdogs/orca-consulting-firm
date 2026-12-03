# BRIEF — Idea Scorer

- Project ID: 2026-12-02-idea-scorer
- Workspace Path: /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v3-live-acceptance

## 1. Goal
Small Python CLI to score and compare hackathon ideas.

## 2. Constraints
- Fields: impact, feasibility, novelty (each 0-10).
- Weighted score = 0.5*impact + 0.3*feasibility + 0.2*novelty (must preserve exactly).
- Stdlib only; runs on Python 3.9+.

## 3. Acceptance Criteria
- [x] `artifacts/scorer.py` ranks ideas best-first with weighted score.
- [x] Invalid input (out of range / malformed) rejected with error.
- [x] `python3 artifacts/scorer.py --test` passes.

## 4. Task State
| Task | Owner | State |
|------|-------|-------|
| Create project + BRIEF | Atlas | done |
| Build scorer.py + smoke test | Atlas (direct) | done, smoke test passed |
| Add artifacts/sample_ideas.json (3 ideas) | Atlas (direct) | done |
| Verify scorer.py ranks sample ideas | Atlas (direct) | done, see Evidence |
| Quick fix: default leaderboard title -> 'Hackathon Pitch Leaderboard' | Atlas (direct, bounded) | done, see Evidence |
| Independent review (Gauge) | — | not requested |

## 5. Orca Runs
None. All work done directly by Atlas (task_a6297f7084fb).

## Evidence (2026-12-02)
- `python3 artifacts/scorer.py --test` -> `smoke test OK`.
- scorer.py has no JSON input; sample_ideas.json fields were mapped to `Name:i,f,n` args and run through the CLI (scorer.py unchanged).
- Ranking: 1. AI Hackathon Judge Assistant 7.60; 2. Offline-First Field Notes 7.10; 3. Campus Lost & Found Map 6.30. Matches hand-computed weighted scores (0.5/0.3/0.2); no ties.
- Invalid input `Bad:11,1,1` -> `error: fields must be in 0..10, got 11.0`, exit 2.

## Evidence: bounded direct fix (2026-12-02)
- Change: `artifacts/formatter.py` `render_leaderboard` default `title` 'Hackathon Idea Leaderboard' -> 'Hackathon Pitch Leaderboard'. One line, no other files touched.
- Done directly by Atlas; no Helm, WORKSTREAMS.md, or sub-workers used.
- `python3 FINAL_DELIVERABLE/idea_cli.py artifacts/sample_ideas.json` -> exit 0, heading `# Hackathon Pitch Leaderboard`; scores 7.60 / 7.10 / 6.30 (ranks 1-3 unchanged).
- `python3 artifacts/formatter.py --test` self-check output still renders the table (tail shown); no assertion error.
- Not run: Gauge review (not requested). Any digest-bound approval of formatter.py, if later recorded, must be rechecked.

## 6. Next Action
Add a `--json <file>` flag to scorer.py so sample_ideas.json loads directly (currently bridged by hand). Optional after that: CSV input, tie-break rules, or Gauge review if delivery needs independent approval.
