# Independent QA Review (`qa/REVIEW-round-<N>.md`)

- **Reviewer:** Gauge
- **Coordinator:** `<Helm / Atlas>`
- **Round:** `<N> of <Max>`
- **Verdict:** `CHANGES_REQUIRED` | `APPROVED` | `ESCALATE_CIRCUIT_BREAKER`

---

## 1. Acceptance Criteria Audit (Against `BRIEF.md`)
| Criterion | Status | Evidence / File Path |
| :--- | :--- | :--- |
| `AC-1` | `PASS` / `FAIL` | `<file#section or test output>` |
| `AC-2` | `PASS` / `FAIL` | `<file#section or test output>` |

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
> **@Helm (or @Atlas):** Round `<N>` found `<X>` BLOCKER defect(s). Please route each item to its listed owner, verify the fix, and re-submit for Round `<N+1>` review.

*(If `APPROVED`:)*
> **@Helm (or @Atlas):** All acceptance criteria and preserved numbers are verified. **APPROVED** for Partner delivery (or Vex Red-Team pass if staffed).
