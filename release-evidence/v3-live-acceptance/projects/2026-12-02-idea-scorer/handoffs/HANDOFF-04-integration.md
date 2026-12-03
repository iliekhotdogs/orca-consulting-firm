# HANDOFF-04 — Integration (Forge)

## Output path
- /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v3-live-acceptance/projects/2026-12-02-idea-scorer/FINAL_DELIVERABLE/idea_cli.py

## What it does
`idea_cli.py <ideas.json|ideas.csv>`: `importer.load_ideas` -> `scorer.score` per idea -> sort best-first (stable) -> `formatter.render_leaderboard`. Imports the artifacts modules directly (no copies), so logic is not duplicated. Errors: `error: ...` on stderr, exit 2. Stdlib only.

## Formula (preserved, via scorer.score, WEIGHTS = (0.5, 0.3, 0.2))
`0.5*impact + 0.3*feasibility + 0.2*novelty` -> 7.60, 7.10, 6.30

## Command and output (exit 0)
```
$ python3 FINAL_DELIVERABLE/idea_cli.py artifacts/sample_ideas.json
# Hackathon Idea Leaderboard

| Rank | Idea | Impact | Feasibility | Novelty | Score |
|-----:|------|-------:|------------:|--------:|------:|
| 1 | AI Hackathon Judge Assistant | 9.00 | 5.00 | 8.00 | 7.60 |
| 2 | Offline-First Field Notes | 8.00 | 7.00 | 5.00 | 7.10 |
| 3 | Campus Lost & Found Map | 6.00 | 9.00 | 3.00 | 6.30 |
```
Missing file: `error: [Errno 2] No such file or directory: 'nope.json'`, exit 2.

## Notes
Artifacts located relative to the script's own path; keep the project layout. Only the two owned files were touched.
