# Project Record (`BRIEF.md`)

*(Canonical durable source of project state. Read this first to resume any session; update at every meaningful transition.)*

- **Project ID:** `2026-12-02-pitch-ranker`
- **Project:** Hackathon Pitch Ranker
- **Workspace Path:** `/Users/wesleypang/Documents/gemini/consulting-firm/release-evidence/v4-live-acceptance/projects/2026-12-02-pitch-ranker`
- **Owner / Entry Point:** Atlas
- **Active Coordinator:** `Atlas`
- **Active Route:** `Big`
- **Current Workflow Mode:** `Direct (Atlas)`
- **PRD:** `projects/2026-12-02-pitch-ranker/BRIEF.md`
- **Orca Run ID:** `None`
- **Latest QA Approval:** `None`
- **External / Destructive Actions Permitted:** `None without explicit user approval`

---

## 1. Goal & Context
Rank hackathon pitches with transparent weighted scoring, tie-breaking, and Markdown/CSV exports.

## 2. Constraints & Must-Preserve Facts / Numbers
- Local-first; no external/destructive actions without explicit user approval

## 3. Definition of Done (Acceptance Criteria)
- [ ] `AC-01:` Compute weighted score = 0.5*impact + 0.3*feasibility + 0.2*novelty
- [ ] `AC-02:` Display clean CLI banner titled Hackathon Pitch Ranker
- [ ] `AC-03:` Tie-breaking: order by rounded (2-decimal) score desc, then impact desc, then feasibility desc, then name asc; ranks are distinct 1..N (no shared ranks). Recipe: `verification/RECIPE-tiebreaker.md`
- [ ] `AC-04:` Integrated export CLI `FINAL_DELIVERABLE/ranker_cli.py` prints the banner and writes Markdown and CSV exports of the ranked pitches (rank, name, impact, feasibility, novelty, score), ordered per `AC-03`

## 4. Execution Summary (Required for Big Requests)
*(Populate before dispatch on Big requests; omit or keep brief on Small requests.)*
- **Work to do:** (1) Fix tie-break in scorer (`AC-03`), delivered into `FINAL_DELIVERABLE/`. (2) Build `FINAL_DELIVERABLE/ranker_cli.py`: banner + Markdown + CSV export using the fixed scorer (`AC-04`). (3) Keep weighted score and banner behavior unchanged (`AC-01`, `AC-02`). Exclusions: shared/tied ranks, new scoring weights, external services, network or destructive actions, merge/deploy.
- **Agents and ownership:** `Atlas` owns BRIEF, recipes, and integration sign-off. Worker W1 (scorer tie-break fix, owns `FINAL_DELIVERABLE/scorer.py`). Worker W2 (export CLI, owns `FINAL_DELIVERABLE/ranker_cli.py`, depends on W1). Integrator: `Atlas`. Reviewer: `Gauge` (independent). `Helm` coordinates W1 -> W2 because outputs are dependent. No workers dispatched yet.
- **PRD to follow:** `projects/2026-12-02-pitch-ranker/BRIEF.md` (Section 3: `AC-01`, `AC-02`, `AC-03`, `AC-04`)
- **Proof of completion:** `verification/RECIPE-tiebreaker.md` baseline FAIL recorded (`verification/evidence/RECIPE-tiebreaker-baseline.txt`), then PASS after fix (`...-after.txt`) for `AC-03`. `AC-04`: run `python3 FINAL_DELIVERABLE/ranker_cli.py` on `artifacts/sample_pitches.json`; Markdown and CSV rows must read BetaVision, AlphaBot, GammaSync with scores 7.60, 7.60, 6.60 (evidence under `verification/evidence/`). `AC-01`/`AC-02`: scorer check and `python3 artifacts/banner.py`. Then Gauge review and `bin/atlas verify-approval <project-dir> --package FINAL_DELIVERABLE`.
- **Decisions and assumptions:** Resolved: tie-break policy (see Decisions Log, QUESTION-01). Assumed: CLI input is a JSON list like `sample_pitches.json`; export file names/paths are chosen by W2 and documented in its handoff; Python 3 stdlib only. Awaiting authorization: any merge, deploy, or external action.

## 5. Decisions Log
| Date | Decision | Rationale / Owner |
| :--- | :--- | :--- |
| 2026-12-02 | Initialized project record `2026-12-02-pitch-ranker` (Route: `Big`) | Atlas |
| 2026-12-02 | QUESTION-01 answered by user: accept recommended tie-break policy. Tie = equal 2-decimal rounded score; order by impact desc, then feasibility desc, then name asc; distinct ranks 1..N. Adds `AC-03` and `AC-04` | User / Atlas |
| 2026-12-02 | Small request: fixed typo `Rankr` -> `Ranker` in `artifacts/banner.py`; no grilling, PRD, or Helm | Atlas |

## 6. Task State & Orca Tracking
| Task ID | Orca Task / Dispatch ID | Owner | Prerequisites | Inputs | Expected Output | AC IDs | Shared Files / Integrator | Check | Status | Evidence / Blocker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T-1` | `direct` | `Atlas` | None | `BRIEF.md` | First useful artifact | `AC-01` | None / `Atlas` | Focused check | `IN_PROGRESS` | Pending first step |

## 7. Artifact Locations & Verification Evidence
- `BRIEF.md` — Canonical project record
- `verification/RECIPE-tiebreaker.md` — AC-03 replayable recipe. Baseline run 2026-12-02: **FAIL** (got `AlphaBot,BetaVision,GammaSync`, expected `BetaVision,AlphaBot,GammaSync`); evidence `verification/evidence/RECIPE-tiebreaker-baseline.txt`. Seeded bug in `artifacts/scorer.py` (ties by lowest impact) confirmed.
- `discovery/QUESTION-01.md` — answered
- `artifacts/banner.py` — CLI banner. Typo fix verified 2026-12-02 (`AC-02`): `python3 artifacts/banner.py` prints `# Hackathon Pitch Ranker`. Not independently approved by Gauge.

## 8. Current Status & Next Action
- **Current Status:** Banner typo fixed and verified by running `banner.py` (Small request). `AC-01`..`AC-04` open. QUESTION-01 resolved; execution summary written; tie-break baseline FAIL recorded; no workers dispatched.
- **Blockers:** None
- **Next Useful Action:** On user go-ahead, dispatch W1 (scorer fix) then W2 (export CLI) via Helm; rerun RECIPE-tiebreaker for the after-fix PASS.
