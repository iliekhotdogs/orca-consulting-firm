# Independent QA Review (`qa/REVIEW-round-<N>.md`)

- **Reviewer:** Gauge
- **Coordinator:** `<Helm / Atlas>`
- **Orca Task / Dispatch ID:** `<task_... / ctx_...>`
- **Package:** `FINAL_DELIVERABLE`
- **Outcome Receipt SHA-256:** `<digest from atlas fishbone finish on Fishbone projects>`
- **Review Scope:** `Full Review` | `Targeted Recheck`
- **Deliverable Version:** `<v1.0 / v1.1>`
- **Git Candidate SHA (if applicable):** `<full SHA>`
- **Prior Review Evidence (if Targeted Recheck):** `<version and qa/REVIEW-round-N.md>`
- **Round:** `<N> of <3 (focused) | 4 (coordinated)>`
- **Verdict:** `CHANGES_REQUIRED` | `APPROVED` | `ESCALATE_CIRCUIT_BREAKER`

---

## 1. Complete Bound Package Manifest (`shasum -a 256 FINAL_DELIVERABLE/*`)
*(Approval applies strictly to this complete manifest. Any added, removed, or modified file—or any newer non-APPROVED review for this package—fails `bin/atlas verify-approval`.)*

| SHA-256 Digest | Artifact Path (relative to project dir) |
| :--- | :--- |
| `<64-char sha256>` | `FINAL_DELIVERABLE/<file>` |

## 2. Spec Compliance Audit (Against `BRIEF.md` & `AC-XX` Criteria)
*(For each carried criterion, cite the prior independent result and explain why the relevant inputs, recipe, and environment still match. Record rerun results and required final checks on the current candidate.)*

| Criterion | Status | Check / Recipe Rerun | Evidence / File Path / Observed Result |
| :--- | :--- | :--- | :--- |
| `AC-01` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<cmd or reason not rerun>` | `<file#section or exact output>` |
| `AC-02` | `PASS` / `FAIL` / `CARRIED_FROM_vX.Y` | `<cmd or reason not rerun>` | `<file#section or exact output>` |

## 3. Quality Audit (Assessed Separately From Spec Compliance)
- **Correctness & Edge Cases:** `<Assessment>`
- **Maintainability & Clarity:** `<Assessment>`
- **Must-Preserve Facts & Numbers:** `<Verified verbatim / discrepancies>`

## 4. Findings (If `CHANGES_REQUIRED` or `ESCALATE_CIRCUIT_BREAKER`)
| Finding ID | Severity | Criterion | File / Location | Expected vs Observed | Owner | Proof Check |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-01` | `BLOCKER` | `AC-01` | `FINAL_DELIVERABLE/<file>:L12` | Expected X, observed Y | `<Bot>` | `<Exact command/recipe>` |

## 5. Prompt to Coordinator
*(If `CHANGES_REQUIRED`:)*
> **@Helm (or @Atlas):** Round `<N>` (`<Deliverable Version>`) found `<X>` BLOCKER finding(s). Route each finding to its owner, verify with the listed proof check, and resubmit for Round `<N+1>` (cap: `<3|4>`).

*(If `APPROVED`:)*
> **@Helm (or @Atlas):** All scoped `AC-XX` criteria and quality checks passed for **`<Deliverable Version>`** (`FINAL_DELIVERABLE`). **APPROVED** strictly for the complete manifest above. Run `bin/atlas verify-approval <project-dir> --package FINAL_DELIVERABLE` immediately before delivery.
