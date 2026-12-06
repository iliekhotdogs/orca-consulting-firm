Check: node test/index.e2e.js (headless Chromium: upload samples/sample.csv, assert 10 #preview tbody tr); node test/parser.test.js
Observed: index.e2e.js -> PASS; parser.test.js -> PASS: sample has 10 rows with the expected first row, and quoted fields parse correctly (run 2026-12-06T04:40:19Z)
Result: PASS
