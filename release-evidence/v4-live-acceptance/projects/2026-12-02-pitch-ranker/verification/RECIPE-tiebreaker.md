# RECIPE-tiebreaker — AC-03 tie-breaking

- **Covers:** `AC-03` (tie-break policy), prerequisite for `AC-04` ordering.
- **Setup:** Run from the project dir. Fixture `artifacts/sample_pitches.json` (AlphaBot 7.60 impact 8; BetaVision 7.60 impact 10; GammaSync 6.60). AlphaBot and BetaVision tie on rounded score.
- **Action:**
  ```sh
  python3 -I -c "import json,sys; sys.path.insert(0,'artifacts'); from scorer import rank_pitches; print(','.join(p['name'] for p in rank_pitches(json.load(open('artifacts/sample_pitches.json')))))"
  ```
  After the fix the scorer lives at `FINAL_DELIVERABLE/`; change `artifacts` to that path in the `sys.path.insert` only. Fixture stays the same.
- **Pass condition:** stdout is exactly `BetaVision,AlphaBot,GammaSync` (highest impact wins the tie; distinct ranks 1..N). Any other order = FAIL. Exit code of the check is 0 on PASS, 1 on FAIL when piped through `| grep -qx 'BetaVision,AlphaBot,GammaSync'`.
- **Evidence:** `verification/evidence/RECIPE-tiebreaker-baseline.txt` (before fix, expected FAIL) and `verification/evidence/RECIPE-tiebreaker-after.txt` (after fix, expected PASS). Each holds the command, stdout, and verdict.
