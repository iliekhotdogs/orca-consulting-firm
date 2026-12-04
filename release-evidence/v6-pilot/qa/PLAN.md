# Gauge plan check: interval-timer

Verdict: CHANGES_REQUIRED

Inputs reviewed: `BRIEF.md`, `FISHBONE.json`, repo root (`package.json`, `index.html`, `README.md`). Node v24.21.0.

The recorded decisions are sound. Fix the three blocking items below in the brief and the Fishbone before dispatch. Each fix is a one-line decision or an outputs edit. None needs a new owner question.

## Blocking findings

### B-1. Root `package.json` has `"type": "module"`, which conflicts with Decision 3 (CommonJS engine)

Decision 3 says the engine is CommonJS for Node and a classic script in the browser. Under `"type": "module"`, Node loads every `.js` file as ESM. In ESM, `module.exports` throws `ReferenceError: module is not defined`. A `typeof module` guard avoids the crash, but then the module exports nothing to the tests. A `.cjs` engine works in Node, but a `file://` classic `<script src="*.cjs">` depends on how the browser guesses the MIME type, so the AC-02 path is fragile.

Required fix: record one decision and give FB-01 ownership of `package.json`. Recommended decision: remove `"type": "module"` from `package.json`, and write the engine as a plain `.js` UMD-style file (`module.exports` when `module` exists, else `globalThis.IntervalTimer`). Use `.cjs` or `.js` CommonJS tests under the default `node --test` discovery.

### B-2. Fishbone outputs leave out the deliverable files, so ownership and the outcome check are undefined

- FB-01 lists only `artifacts/FB-01.md`. The engine and test file paths are not named.
- FB-03 does not list `index.html`, or any UI script it adds.
- FB-04 lists only `artifacts/FB-04.md`. AC-04 needs the root `README.md`. That file already exists and has pilot text, so the plan must say whether FB-04 replaces it or adds to it.

Without named paths, two parallel workers cannot prove that their file sets are disjoint. The outcome check also cannot confirm the deliverables.

Required fix: name the paths in `outputs`, for example:

- FB-01: `timer.js`, `test/timer.test.cjs`, `package.json`
- FB-03: `index.html`, `app.js`
- FB-04: `README.md`, replacing the current text and keeping the open and test lines

### B-3. Engine contract leaves boundary and completion semantics open, but FB-03 and FB-04 rely on them

The shared interface does not define:

1. Exact boundary behavior. Example: does `advanceTimer` with exactly 20000 ms of a 20 s work phase return work with `remainingMs: 0`, or the next phase at full length? This choice decides whether the UI ever shows `0` before it switches phase.
2. The fields of the `complete` state. Proposed: `round === rounds`, `remainingMs === 0`.
3. What happens when `restSeconds === 0`. Proposed: skip the rest phase entirely; never emit a zero-length rest state.
4. Invalid `advanceTimer` input (negative, `NaN` or `Infinity` elapsed). Throw, or clamp? Decision 4 says only that the input "is" finite and nonnegative.

Required fix: add these four rules to "Shared timer interface". Recommended rules: a phase ends when its remaining time reaches 0, and the next phase starts in the same call; complete means `round = rounds` and `remainingMs = 0`; zero rest is skipped; invalid elapsed input throws `RangeError`. FB-01 tests should assert each rule.

## Hidden decisions (non-blocking; record them so workers do not guess)

- Browser verification tool for AC-02 and FB-03. The constraint "no dependencies beyond Node built-ins" is about the product. Say whether `npx playwright` or another external browser tool is allowed for verification only, and that it must not be added to `package.json`. Otherwise Forge may refuse it or add it as a dependency.
- Decision 2 says Scout picks the "longer research-backed preset". FB-03 must not invent values while FB-02 is still open. Give FB-02's artifact a fixed values table (name, work, rest, rounds, citation) that FB-03 copies verbatim.

## Wider parallel cut (safe)

The interface is already fixed in the brief. Once B-1 to B-3 are fixed, FB-03 does not need to wait for FB-01:

- Wave 1, in parallel:
  - FB-01: engine, tests and `package.json`.
  - FB-02: presets.
  - FB-03a: Forge builds `index.html` and `app.js` against the documented contract, with a temporary placeholder preset list.
  - FB-04a: Quill drafts the README structure from the brief.
- Wave 2:
  - FB-03b: integrate the real engine and FB-02 values, then run the browser check and take the screenshot.
  - FB-04b: finalize the README against the integrated UI.

The file sets are disjoint across wave 1 once B-2 names them. This roughly removes the 12-minute FB-01 wait from the critical path.

## Nits

- BRIEF Section 6 still shows only the placeholder `T-1 direct Atlas`. Replace it with the FB-01 to FB-04 rows before dispatch.
- `outcome_check` says "all four job evidence files". FB-02's evidence is `preset-sources.md`, not `FB-02.md`. List the four paths explicitly.
