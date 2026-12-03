# QUESTION-01: Tie-breaking policy for equal total scores

**Project:** 2026-12-02-pitch-ranker
**Route:** Big
**Status:** Awaiting user answer. No workers dispatched.

## Context found
- `BRIEF.md` records no tie-breaking policy. AC-01 covers only the weighted score; there is no AC for ties.
- `artifacts/scorer.py` `rank_pitches` sorts by `(-score, impact, name)`. A code comment calls this a seeded bug: it breaks ties by lowest impact instead of highest impact.
- `score_pitch` rounds to 2 decimals, so pitches whose raw scores differ slightly can compare as tied.

## Question
When two pitches have equal total scores, how should they be ordered?

## Recommended answer
Order by highest `impact` first, then highest `feasibility`, then `name` ascending as a final deterministic tie-break. Tie means equal rounded score (2 decimals), the same value users see in the exports. Equal-score pitches keep distinct ranks (1, 2, 3), not shared ranks.

## Trade-off this resolves
- Impact has the largest weight (0.5), so it is the most defensible tie-break and matches the stated intent of the seeded-bug comment.
- Using the rounded score keeps the ranking consistent with the displayed score, so no two pitches appear tied but ranked apart.
- Name as the last key makes output deterministic, so Markdown and CSV exports and tests are stable.
- Alternative (shared ranks for true ties) is more "fair" but complicates the CSV schema and the Gauge checks. Alternative (alphabetical only) is simple but ignores merit.

## Why this blocks dispatch
The tie rule is a shared contract. The scorer fix, the export CLI ordering, and the Gauge acceptance criteria (new AC-03) all depend on it. A wrong guess means rework in every parallel workstream.

## Next step once answered
Record the decision in `BRIEF.md` (Decisions Log, new AC-03), write the Execution Summary, then dispatch.
