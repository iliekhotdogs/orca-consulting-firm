# File-Based Handoff Manifest (`HANDOFF-<id>-<bot>.md`)

*(Use whenever outputs cross agents, feed integration, or carry quantitative figures/constraints that must be preserved verbatim.)*

- **Workstream / Task ID:** `<WS-X or Task-X>`
- **From:** `<Bot Name>`
- **To:** `<Helm / Atlas>` (and downstream owners: `<Bot Names>`)
- **Status:** `COMPLETE` | `BLOCKED`

## 1. Output Files Produced
- `artifacts/<filename>` — `<1-line description>`

## 2. Must-Preserve Facts, Numbers & Constraints
*(Downstream bots MUST carry these forward verbatim; Gauge will audit them when independent QA runs.)*
- `<Exact number / dollar amount / date / metric / API contract>`

## 3. Verification Performed
- `<Tests run, calculations cross-checked, links verified, or exact command output>`

## 4. Assumptions & Open Risks
- `<Assumption 1>`

## 5. Blockers (If Status = BLOCKED)
- **Blocker:** `<Exact description>`
- **Needed to Unblock:** `<Specific input, file, or user decision>`
