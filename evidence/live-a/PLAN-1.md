# PLAN-1 — Gauge plan check, 2026-12-05-csv-import

**Verdict: PLAN CHANGES**

Read: `BRIEF.md`, `FISHBONE.json`, `orders/FB-01..04.md`, `samples/sample.csv` (header `id,name,city,score` + 10 data rows, no quoting, trailing newline).

The graph is sound. FB-01, FB-02 and FB-03 have no shared files and can run in parallel. FB-04 depends on all three and owns `src/index.html` alone. FB-05 stays pending as intended. AC-02 is covered by FB-02 and AC-01 by FB-04. One check cannot be verified as written.

## Blocking findings

1. **FB-04: the check for AC-01 cannot be verified as written.** "Open src/index.html in a browser… confirm 10 rows render" asks the worker to report its own result. No command, no selector, and no evidence format is given. The `outcome_check` repeats the same gap. Under this check the job that closes AC-01 cannot fail in a way a reviewer can reproduce.
   **Fix:** add a scripted check to FB-04. Add `repo:test/index.e2e.js` as an output: a Playwright script that opens `file://…/src/index.html`, calls `setInputFiles('samples/sample.csv')` and asserts `#preview tbody tr` count === 10 (body rows only, so the header row is not counted). Set the check to `npx playwright test test/index.e2e.js`, or `node test/index.e2e.js` if Playwright is used as a library. Update `outcome_check` to match. If no browser runner is available, say so on the board and leave AC-01 for a human to check by hand. Do not accept a "confirmed" line from the worker as proof.

## Nits (max 3)

1. **FB-05 AC tag.** FB-05 is tagged `AC-01` but is meant to stay pending. If AC status is worked out from job status, AC-01 can never close. AC-01 also says "in the browser", not "published". Remove the AC tag from FB-05, or give it its own release AC.
2. **BRIEF drift.** §4 still says "Pending scoping". §6 lists only `T-1 direct / IN_PROGRESS`. Neither reflects FB-01..05. Sync them before dispatch so the canonical record matches the board.
3. **FB-02 / FB-04 small hidden decisions.** (a) FB-02's test must resolve `samples/sample.csv` through `__dirname`, so the check works from any cwd. (b) FB-04 "inline or load" renderTable from an `.html` file really means copying the code. To avoid the duplicate, FB-03 could output `src/table.js` instead, if that is wanted. FB-01's dependency is weak: FB-04 should render whatever headers it finds. FB-01 could be dropped with no effect on AC.
