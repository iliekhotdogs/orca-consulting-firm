# REVIEW round 1 — final interval timer review

Verdict: APPROVED

- Reviewer: Gauge (fresh context), work order `orders/REVIEW-1.md`, mode review.
- Scope: `git diff c1ec521 abf7e3c -- index.html app.js timer.js test/timer.test.cjs package.json README.md`.
- Freeze check: `git diff --stat abf7e3c HEAD` on those product files is empty, so the working tree at `1bc0f91` matches the frozen product.

## Acceptance criteria

| AC | Result | Evidence |
| :--- | :--- | :--- |
| AC-01 | PASS | `timer.js` is a pure IIFE with no DOM or clock access. It exports `createTimer` and `advanceTimer` through CommonJS in Node and `globalThis.IntervalTimer` in the browser. It validates the brief's ranges, throws RangeError on bad elapsed input (also on a complete state), handles exact boundaries, zero rest and multi-phase catch-up, and does not mutate input. I ran `npm test` myself: 10 tests, 10 pass, 0 fail, 0 skipped. `package.json` has no dependencies. Removing `"type": "module"` is needed for the CommonJS test file and the classic script. |
| AC-02 | PASS | `index.html` provides preset, work, rest and rounds inputs, plus Start, Pause/Resume and Reset. It shows phase, status, round and remaining seconds (`Math.ceil(remainingMs / 1000)`). `app.js` uses `performance.now()` deltas, so delayed ticks catch up. Controls lock while running or paused. FB-05 covers the full interaction matrix in headless Chrome and captured `artifacts/interval-timer.png`. I checked that screenshot: Work, Paused, Round 1 of 2, 2 seconds, Resume enabled. |
| AC-03 | PASS | `artifacts/preset-sources.md` cites Tabata et al. 1996 (PMID 8897392) for 20/10/8 and Little et al. 2010 (PMC2849965) for 60/75/8. It quotes each abstract and records the adaptations and what was not confirmed. The `<option>` data attributes and README values match. |
| AC-04 | PASS | README covers opening via file URL, presets, ranges, Start/Pause/Resume/Reset, end behavior, the preset source link and `npm test`. This matches the brief's decisions and the observed UI. |

## Independent browser smoke check

Tooling: ephemeral `playwright-core@1.49.1` installed in the session scratchpad, outside the repo, driving installed Google Chrome headless. No repo files were changed.

1. Opened `file:///Users/wesleypang/orca/v6-pilot/index.html`. Initial display: `Work | Ready | Round 1 of 8 | 20`.
2. Entered 2 s work, 1 s rest, 2 rounds. Preset switched to `custom`.
3. Pressed Start and sampled the display every 40 ms (time in ms after Start):
   - 0 `Work | Running | Round 1 of 2 | 2`
   - 1022 `Work | Running | Round 1 of 2 | 1`
   - 2046 `Rest | Running | Round 1 of 2 | 1`
   - 3025 `Work | Running | Round 2 of 2 | 2`
   - 4019 `Work | Running | Round 2 of 2 | 1`
   - 5040 `Complete | Complete | Round 2 of 2 | 0`
4. At completion, Start and the fields were enabled and Pause was disabled. The screenshot showed Complete, Round 2 of 2, 0 seconds remaining. No trailing rest ran after the last work interval.
5. Console errors and uncaught page errors: 0.

This shows the expected 5 s total (2 + 1 + 2) and the brief's ending rule.

## Blocking findings

None.

## Nits (non-blocking)

1. The footer "Preset sources" link opens raw Markdown from the file URL. This works, but it reads as plain text in the browser.
2. `advanceTimer` does not validate the `state` argument. A malformed state, such as `remainingMs` of 0 or below on a non-final phase, is handled only because the loop advances phases. This is fine for the internal API. Add a guard if the engine is reused.
3. `package.json` still uses the name `v6-pilot`. This is cosmetic.
