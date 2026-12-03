# Independent QA Review (`qa/REVIEW-round-<N>.md`)

- **Reviewer:** Gauge
- **Coordinator:** `<Helm / Atlas>`
- **Orca Task / Dispatch ID:** `<task_... / disp_...>`
- **Review Scope:** `Full Review` | `Targeted Recheck (post-approval substantive edit)`
- **Deliverable Version:** `<v1.0 / v1.1>`
- **Prior Approved Version (if Targeted Recheck):** `<None / v1.0 (qa/REVIEW-round-1.md)>`
- **Round:** `<N> of <3 (focused) | 4 (coordinated)>`
- **Verdict:** `CHANGES_REQUIRED` | `APPROVED` | `ESCALATE_CIRCUIT_BREAKER`

---

## 1. Bound Artifact Digests (`bin/atlas digest`)
*(Approval applies strictly to these exact SHA-256 digests. Run `bin/atlas verify-approval <project-dir>` before delivery to confirm zero post-approval drift.)*

| SHA-256 Digest | Artifact Path (relative to project dir) |
| :--- | :--- |
| `<64-char sha256>` | `FINAL_DELIVERABLE/<file>` |

## 2. Acceptance Criteria Audit (Against `BRIEF.md`)
*(In a Targeted Recheck, mark unaffected criteria as `CARRIED_FROM_vX.Y` and re-verify every affected criterion.)*

| Criterion | Status | Evidence / File Path / Command Result |
| :--- | :--- | :--- |
| `AC-1` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<file#section or test output>` |
| `AC-2` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<file#section or test output>` |

## 3. Must-Preserve Facts & Numbers Audit
| Fact / Figure (from `BRIEF.md` & `HANDOFF`s) | Preserved Verbatim? | Location Checked |
| :--- | :--- | :--- |
| `<e.g., $125,000 capex>` | `YES` / `NO` | `FINAL_DELIVERABLE/<file>` |

## 4. Defects to Fix (If `CHANGES_REQUIRED`)
1. **[BLOCKER]** `FINAL_DELIVERABLE/<file>` (Section/Line X) — **Owner:** `<Bot>`
   - **Expected:** `<requirement>`
   - **Actual:** `<what is wrong or missing>`
   - **Fix Required:** `<exact change>`

## 5. Prompt to Coordinator
*(If `CHANGES_REQUIRED`:)*
> **@Helm (or @Atlas):** Round `<N>` (`<Deliverable Version>`) found `<X>` BLOCKER defect(s). Please route each item to its listed owner, verify the fix, and re-submit for Round `<N+1>` review.

*(If `APPROVED`:)*
> **@Helm (or @Atlas):** All scoped acceptance criteria and preserved numbers are verified for **`<Deliverable Version>`** (digests bound above). **APPROVED** for this exact version. Any subsequent modification invalidates this approval (`atlas verify-approval`) and requires a targeted recheck before delivery.
