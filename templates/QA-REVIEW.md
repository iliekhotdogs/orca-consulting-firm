# Independent QA Review (`qa/REVIEW-round-<N>.md`)

- **Reviewer:** Gauge
- **Coordinator:** `<Helm / Atlas>`
- **Review Scope:** `Full Review` | `Targeted Recheck (post-approval substantive edit)`
- **Deliverable Version / Fingerprint:** `<e.g., v1.0 — file list + timestamp or commit hash>`
- **Prior Approved Version (if Targeted Recheck):** `<None / v1.0 (qa/REVIEW-round-1.md)>`
- **Round:** `<N> of <3 (focused) | 4 (coordinated)>`
- **Verdict:** `CHANGES_REQUIRED` | `APPROVED` | `ESCALATE_CIRCUIT_BREAKER`

---

## 1. Acceptance Criteria Audit (Against `BRIEF.md`)
*(In a Targeted Recheck, mark unaffected criteria as `CARRIED_FROM_vX.Y` and re-verify all affected criteria.)*

| Criterion | Status | Evidence / File Path |
| :--- | :--- | :--- |
| `AC-1` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<file#section or test output>` |
| `AC-2` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<file#section or test output>` |

## 2. Must-Preserve Facts & Numbers Audit
| Fact / Figure (from `BRIEF.md` & `HANDOFF`s) | Preserved Verbatim? | Location Checked |
| :--- | :--- | :--- |
| `<e.g., $125,000 capex>` | `YES` / `NO` | `FINAL_DELIVERABLE/<file>` |

## 3. Defects to Fix (If `CHANGES_REQUIRED`)
1. **[BLOCKER]** `FINAL_DELIVERABLE/<file>` (Section/Line X) — **Owner:** `<Bot>`
   - **Expected:** `<requirement>`
   - **Actual:** `<what is wrong or missing>`
   - **Fix Required:** `<exact change>`

## 4. Prompt to Coordinator
*(If `CHANGES_REQUIRED`:)*
> **@Helm (or @Atlas):** Round `<N>` (`<Deliverable Version>`) found `<X>` BLOCKER defect(s). Please route each item to its listed owner, verify the fix, and re-submit for Round `<N+1>` review.

*(If `APPROVED`:)*
> **@Helm (or @Atlas):** All scoped acceptance criteria and preserved numbers are verified for **`<Deliverable Version>`**. **APPROVED** for this exact version. *(Note: Any subsequent substantive edit by Vex or another agent invalidates this approval for the modified areas and requires a targeted recheck before delivery.)*
