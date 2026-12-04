# Project Record (`BRIEF.md`)

*(Canonical durable source of project state. Read this first to resume any session; update at every meaningful transition.)*

- **Project ID:** `2026-12-03-interval-timer`
- **Project:** interval-timer
- **Workspace Path:** `/Users/wesleypang/orca/v6-pilot/projects/2026-12-03-interval-timer`
- **Owner / Entry Point:** Atlas
- **Active Coordinator:** `Atlas`
- **Active Route:** `Big`
- **Current Workflow Mode:** `Native Orca workers`
- **PRD:** `Decisions and criteria in this brief`
- **Execution Plan:** `FISHBONE.json`
- **Orca Run ID:** `run_f360d0774064`
- **Latest QA Approval:** `APPROVED` in qa/REVIEW-round-1.md
- **External / Destructive Actions Permitted:** `None without explicit user approval`

---

## 1. Goal & Context
Turn index.html into a working interval timer for strength and HIIT workouts

## 2. Constraints & Must-Preserve Facts / Numbers
- No dependencies beyond Node built-ins. No build step. Local edits, commits and merges only. No push, PR or deploy.

## 3. Definition of Done (Acceptance Criteria)
- [x] `AC-01:` Timer logic for work/rest seconds and rounds lives in a pure JS module with node --test unit tests that pass via npm test.
- [x] `AC-02:` index.html lets the user set work, rest and rounds, start, pause and reset, and see the current phase and remaining seconds. Verify in a real browser with a screenshot.
- [x] `AC-03:` Default presets come from a cited source and are recorded in a cited artifact.
- [x] `AC-04:` README explains how to use the timer.

## 4. Execution Summary (Required for Big Requests)
*(Populate before dispatch on Big requests; omit or keep brief on Small requests.)*
- **Work to do:** Engine, cited presets, browser interface, and README
- **Agents and ownership:** Forge, Scout, Quill and Gauge, coordinated by Atlas
- **PRD to follow:** `Decisions and criteria in this brief` (`AC-01`)
- **Proof of completion:** Focused verification check recorded in Section 6
- **Decisions and assumptions:** See Decisions Log below

## 5. Decisions Log
| Date | Decision | Rationale / Owner |
| :--- | :--- | :--- |
| 2026-12-03 | Initialized project record `2026-12-03-interval-timer` (Route: `Big`) | Atlas |

## 6. Task State & Orca Tracking
| Task ID | Orca Task / Dispatch ID | Owner | Prerequisites | Inputs | Expected Output | AC IDs | Shared Files / Integrator | Check | Status | Evidence / Blocker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `FB-01` | `ctx_ff9135efddb9` | Forge | None | BRIEF.md | timer.js, test/timer.test.cjs, package.json | AC-01 | Atlas | See Fishbone | VERIFIED | `verification/evidence/FB-01.md` |
| `FB-02` | `ctx_9f63ad7337ec` | Scout | None | BRIEF.md | artifacts/preset-sources.md | AC-03 | Atlas | See Fishbone | VERIFIED | `verification/evidence/FB-02.md` |
| `FB-03` | `ctx_bab1484d8ecb` | Forge | None | BRIEF.md | index.html, app.js | AC-02, AC-03 | Atlas | See Fishbone | VERIFIED | `verification/evidence/FB-03.md` |
| `FB-04` | `ctx_41662de75d13` | Quill | None | BRIEF.md | README.md | AC-04 | Atlas | See Fishbone | VERIFIED | `verification/evidence/FB-04.md` |
| `FB-05` | `ctx_6ac72ce11dbe` | Forge | FB-01, FB-02, FB-03, FB-04 | BRIEF.md | artifacts/interval-timer.png, artifacts/FB-05.md | AC-02, AC-03, AC-04 | Atlas | See Fishbone | VERIFIED | `verification/evidence/FB-05.md` |

## 7. Artifact Locations & Verification Evidence
- `BRIEF.md` — Canonical project record
- `FINAL_DELIVERABLE/README.md` — Product and evidence links
- `verification/evidence/FISHBONE-OUTCOME.md` — Integrated check
- `qa/REVIEW-round-1.md` — Final Gauge verdict

## 8. Current Status & Next Action
- **Current Status:** Delivered locally. All acceptance criteria passed and Gauge approved the final product in one review round.
- **Blockers:** None
- **Next Useful Action:** None. Open index.html directly in a browser to use the timer.

## Unattended decision round

1. Should the timer start with Work and finish after the last Work interval, with Rest only between rounds? Yes. This also supports one-round workouts and zero-second rest.
2. Should the default be Tabata 20 seconds work, 10 seconds rest, 8 rounds, with one longer research-backed preset and editable custom settings? Yes. Scout will verify the source values and explain any adaptation, including the ending rule.
3. Should the timer run by opening index.html directly in a browser? Yes. Use local classic scripts to avoid a server or build step. Expose the pure engine as CommonJS for Node and through `globalThis.IntervalTimer` in the browser.
4. Should the interface validate whole seconds and rounds, keep settings fixed during a workout, preserve the exact elapsed time when paused, and let Reset reload the current settings? Yes. Work is 1–3600 seconds, rest is 0–3600 seconds, and rounds are 1–999. Use a monotonic browser clock and apply actual elapsed milliseconds so delayed ticks catch up.
5. Should the pilot deliver a visual countdown, phase and round with text controls and visible validation? Yes. Provide Start, Pause or Resume, and Reset. Keep the session in memory.

## Shared timer interface

- `createTimer({workSeconds, restSeconds, rounds})` returns the initial work state or throws on invalid settings.
- `advanceTimer(state, elapsedMs)` returns the next state without mutating the input. Elapsed time is a finite nonnegative number of milliseconds and can cross multiple phases. Calling it on a complete state keeps that state complete.
- The state exposes `phase` (`work`, `rest` or `complete`), one-based `round` (rest follows that round), `remainingMs` and normalized settings. Render seconds with `Math.ceil(remainingMs / 1000)`. The UI owns running and paused status, elapsed time samples, and control availability.

## Delivery tracking

- Orca item 24
- Pilot start 2026-12-03T21:50:24-07:00
- Reply to the requesting Orca message `msg_bdd475a4f0ea` on delivery.
- Outcome and dependencies live in FISHBONE.json.

### Decisions recorded after Gauge plan check

- Keep local classic scripts. Use a plain `timer.js` loaded by the page and CommonJS in Node. FB-01 owns `package.json` and removes the explicit module type after accounting for existing Node callers.
- At an exact boundary, transition to the next phase in the same call. Zero rest skips the Rest phase. The Complete state has `round === settings.rounds` and `remainingMs === 0`. Negative, nonnumeric, NaN and infinite elapsed input throw RangeError, including on a complete state. The settings are in `state.settings`.
- Open `index.html` directly, select a preset or edit any field, then use Start, Pause, Resume and Reset. Controls remain fixed while running or paused. Completion shows zero and allows starting again or editing values. Reset returns to Ready at round one and keeps the configured values.
- Source-backed UI names and settings are **Tabata** (default, work 20, rest 10, rounds 8, [Tabata et al.](https://pubmed.ncbi.nlm.nih.gov/8897392/)) and **Long intervals** (work 60, rest 75, rounds 8, [Little et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC2849965/)). Eight is within each study's reported range. Scout owns the citations and protocol notes in `artifacts/preset-sources.md`.
- Use a real browser for verification, with existing tooling or temporary external tooling outside the repo. The app and its test suite stay dependency-free.
- The Fishbone linter requires `outputs` to be project-relative artifacts. `repo_outputs` names the root product files each job owns. The integration check covers those files directly.
