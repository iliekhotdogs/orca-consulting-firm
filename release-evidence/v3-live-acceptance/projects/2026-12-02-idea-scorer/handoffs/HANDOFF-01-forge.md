# HANDOFF-01 — Forge

## Output paths
- /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v3-live-acceptance/projects/2026-12-02-idea-scorer/artifacts/scorer.py
- /Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v3-live-acceptance/projects/2026-12-02-idea-scorer/handoffs/HANDOFF-01-forge.md

## Change
Added `--json <path>`: loads a JSON array of `{name, impact, feasibility, novelty}` and ranks best-first. Malformed items or out-of-range values give `error: ...` on stderr, exit 2. `--test` and `Name:i,f,n` CLI args unchanged. Stdlib only.

## Formula (preserved, unchanged `WEIGHTS = (0.5, 0.3, 0.2)`)
`0.5*impact + 0.3*feasibility + 0.2*novelty`

## Verification (run from project dir)
```
$ python3 artifacts/scorer.py --test
smoke test OK

$ python3 artifacts/scorer.py --json artifacts/sample_ideas.json
1. AI Hackathon Judge Assistant  7.60
2. Offline-First Field Notes  7.10
3. Campus Lost & Found Map  6.30
```
Both exit 0. Extra checks: CLI args `"A:8,6,4" "B:1,1,1"` -> `1. A  6.60`, `2. B  1.00`; JSON with impact 11 -> `error: fields must be in 0..10, got 11.0`, exit 2.
