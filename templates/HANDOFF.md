# File-Based Handoff Manifest (`HANDOFF-<id>-<bot>.md`)

*(Verified mechanically via `bin/atlas verify-handoff <project-dir> <handoff>`. A worker exiting 0 does NOT unblock downstream tasks until this handoff is `VERIFIED`.)*

- **Workstream / Task ID:** `<T-1A>`
- **Orca Task / Dispatch ID:** `<task_... / ctx_...>`
- **From:** `<Bot Name>`
- **To:** `<Helm / Atlas>` (and downstream integrator: `<Bot Name>`)
- **Applicable AC IDs:** `<AC-01, AC-02>`
- **Status:** `COMPLETE` | `BLOCKED`

## 1. Output Files Produced
- `artifacts/<filename>` — `<1-line description>`

## 2. Must-Preserve Facts, Numbers & Constraints
*(Downstream bots MUST carry these forward verbatim; Gauge audits them during independent QA.)*
- `<Exact number / dollar amount / date / metric / API contract>`

## 3. Verification Performed
- **Recipe / Command:** `<Exact command or verification/RECIPE-<name>.md>`
- **Result:** `<PASS / FAIL + exact observed output>`
- **Evidence Path:** `<path/to/log_or_output>`

## 4. Assumptions & Open Risks
- `<Assumption 1>`

## 5. Blockers (If Status = BLOCKED)
- **Blocker:** `<Exact description>`
- **Needed to Unblock:** `<Specific input, file, or user decision>`
