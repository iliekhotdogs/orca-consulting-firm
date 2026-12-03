# Verification Recipe (`verification/RECIPE-<name>.md`)

*(Project-local replayable verification recipe. For bugs, run this exact recipe before the fix to record the baseline failure and again after the fix to prove resolution.)*

- **Recipe ID:** `REC-01`
- **Target Behavior / AC IDs:** `<AC-01, AC-02>`
- **Owner:** `<Atlas / Forge / Ledger / Quill>`

## 1. Setup
- **Required tools / runtime:** `<e.g., python3 >= 3.9, no network required>`
- **Test data / fixtures:** `<e.g., artifacts/sample_ideas.json>`
- **Prerequisites:** `<e.g., run from project directory>`

## 2. Action
```bash
# Exact command, user interaction, or inspection procedure
python3 FINAL_DELIVERABLE/idea_cli.py --input artifacts/sample_ideas.json
```

## 3. Pass Condition
- `<Exact observable behavior or measurable threshold, e.g., exit code 0, top item score == 7.60, deterministic tie-breaking>`

## 4. Evidence
- **Save output to:** `verification/evidence-<name>.txt`
- **Candidate identity:** `<git commit SHA or bin/atlas digest manifest_sha256>`
- **Baseline result (before fix, if bug):** `<FAIL + observed output>`
- **Post-fix result:** `<PASS + observed output>`
