# PLAN-1 — Gauge plan check, 2026-12-05-csv-import

**Verdict: PLAN OK**

Read: `BRIEF.md` and `FISHBONE.json` (the `-a` and `-b` copies are byte-identical), `orders/FB-01..04.md`, and `samples/sample.csv`. The CSV has the header `id,name,city,score` and 10 data rows, with no quoting.

The fixes from the earlier PLAN-1 pass are on the board:
- FB-04 now has a scripted check (`node test/index.e2e.js`, which asserts that `#preview tbody tr` === 10). `outcome_check` matches it.
- FB-05 has its own release criterion, AC-03, so it no longer blocks AC-01.
- The FB-02 test resolves the fixture path through `__dirname`.

The dependency graph is correct:
- FB-01, FB-02 and FB-03 have no `needs` and share no output files, so they can run in parallel.
- FB-04 needs all three and is the only job that writes `src/index.html` and `test/index.e2e.js`.
- FB-05 needs FB-04, is gated by `requires: ["release"]` and has no order file. It stays pending as intended.

Every criterion has a job:
- AC-01 is covered by FB-04, with a reproducible e2e check.
- AC-02 is covered by FB-02.
- AC-03 is covered by FB-05, which stays pending.

I tested the runner here. `playwright-core` 1.65.2 expects chromium revision 1255, that revision is in `~/Library/Caches/ms-playwright`, and `chromium.launch()` succeeded. So the FB-04 check can actually be run.

## Blocking findings

None.

## Nits (max 3)

1. **FB-03: the check is self-reported.** The check is "Open src/preview.html in a browser and confirm the demo rows render". Nobody else can reproduce that result. FB-04's e2e test catches a broken `renderTable` later, so this does not block. A cheap fix is to make the FB-03 check a one-line headless assertion that `#preview tbody tr` === 3 on `file://…/src/preview.html`, or to state that the e2e test in FB-04 is the proof for FB-03.
2. **FB-02: an unstated decision about the dual export.** `src/parser.js` must work both as a `<script>` file (`window.parseCsv`) and through `require` (`module.exports`). The order should say to guard both exports, for example `if (typeof module !== 'undefined') module.exports = …` and `if (typeof window !== 'undefined') window.parseCsv = …`. Without the guard, FB-04's page throws `module is not defined` and only the e2e test reveals it. Also, FB-02 runs in its own worktree where `node_modules/` (gitignored) is missing. FB-02 does not need it, but FB-04 does, and its order already says to run `npm install`.
3. **BRIEF drift.** §6 tags the row `FB-01..05` with `AC-01, AC-02` but leaves out `AC-03`. §7 lists only `BRIEF.md`, not the outputs that will come. §8 still says "Project initialized… validate FISHBONE.json". Update these before dispatch so the canonical record matches the board.
