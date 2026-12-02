# Product Requirements Document: Orca Consulting Firm v3

- **Status:** Active Specification
- **Version:** 3.0 (Evolution of Orca Consulting Firm v2)
- **Primary Entry Point:** Atlas (Managing Partner)
- **Scope:** Operating model, agent prompts, project state templates, playbooks, and validation walkthrough for the Orca Consulting Firm kit

---

## 1. Product Goal

Make **Atlas** the single entry point for starting, resuming, executing, coordinating, and reviewing projects. A single project must be able to support a quick fix, a focused specialist task, and a multi-workstream build over its lifetime—scaling the workflow up or down to fit the current request without losing context or repeating intake.

---

## 2. Problem Statement (Why v3)

Orca Consulting Firm v2 introduced strong building blocks—a 14-bot bench, Helm as Engagement Manager, file-based handoffs, and Gauge's reviewer-gated QA loop—but coupled them into rigid engagement tiers (`Tier 0`, `Tier 1`, `Tier 2`):

1. **Tangled dimensions:** Fixed tiers coupled project size, staffing count, user approval gates, and QA rigor into one label.
2. **Overlapping boundaries:** Tier 1 (`1–3 bots`) and Tier 2 (`3+ bots`) overlapped at three agents, creating ambiguous routing.
3. **Artificially restricted Atlas:** Hard v2 prohibitions barred Atlas from performing bounded direct work on larger engagements, even when a later request on that project was a simple fix.
4. **Split project state & rigid transitions:** Project context was split across `BRIEF.md` and `STATUS.md`, and moving a project between solo work, focused specialist work, and coordinated multi-workstream work required treating it like a new intake or forcing heavyweight ceremony onto small follow-ups.
5. **Unversioned post-approval edits:** While v2 noted re-verifying after Vex edits, it lacked an explicit rule binding Gauge's approval to a specific deliverable version and requiring a targeted recheck after any post-approval substantive edit.

V3 decouples these concerns into five composable workflows around **one durable project record** so the same project can fluidly shift between workflows over its lifetime.

---

## 3. Goals & Non-Goals

### Goals
- **Single entry point:** Users always talk to Atlas to start, resume, redirect, or wrap up any project.
- **Composable, proportional workflows:** Decouple *execution*, *coordination*, *user approval*, and *independent review* so each is invoked only when it adds value.
- **One durable source of project state:** Maintain a single canonical project record (`BRIEF.md`) capturing goal, constraints, decisions, current status, and next action so any session can resume cleanly without repeating intake.
- **Bounded direct execution by Atlas:** Allow Atlas to perform bounded work directly at any point in a project's lifecycle (initial framing, small edits, quick fixes) while delegating to specialists whenever expertise, independent judgment, or parallel execution adds value.
- **Consequence-based approval gates:** Proceed autonomously on routine, reversible work; pause only for consequential decisions or external/destructive authorizations—never solely because of agent count.
- **Version-bound QA with targeted recheck:** Bind Gauge's `APPROVED` verdict to the exact deliverable version reviewed, and require a targeted Gauge recheck before delivery whenever Vex or another agent makes a substantive edit after approval.
- **Preserve the v2 strengths:** Keep the 14-bot specialist bench, cross-vendor model matrix, file-based handoffs for multi-agent/quantitative work, Helm's parallel coordination, and Gauge's review round limits and escalation circuit-breaker.

### Non-Goals
- **Replacing Orca's runtime or CLI:** V3 defines the operating model, prompts, templates, and playbooks; it does not build a custom orchestrator binary or modify Orca's internals.
- **Removing specialists or shrinking the bench:** All 14 roles (`Atlas`, `Helm`, `Compass`, `Scout`, `Forge`, `Ledger`, `Quill`, `Prism`, `Relay`, `Gauge`, `Vex`, `Grunt 1–3`) remain intact.
- **Eliminating file-based handoffs or QA rigor:** Quantitative preservation (`CL-001`) and independent QA remain core guarantees whenever work crosses agents or stakes warrant them.
- **Mandating live Orca execution as part of this specification:** Validation of the kit itself can be performed via a traced document walkthrough before live Orca runs.

---

## 4. User Scenarios

### Scenario A — Frictionless Start
A user sends Atlas a rough goal ("Help me frame a campus energy-savings pitch and calculator"). Atlas captures the goal, constraints, and definition of done in a lightweight `BRIEF.md` and immediately produces a useful first artifact (a structured problem frame and initial options) without pausing for a staffing sign-off or spinning up Helm.

### Scenario B — Cold Resume Across Sessions
Two days later, the user returns in a fresh session and says "Pick up the campus energy project." Atlas reads `BRIEF.md`, sees the recorded decisions, current status, and next action, and resumes immediately without asking the user to re-explain the project.

### Scenario C — Progressive Scaling (Solo → Specialist → Coordinated Multi-Workstream)
Within that same project, the user asks for a working calculator prototype. Atlas brings in **Forge** for a focused engineering task. Later, the user expands the engagement to include a financial model, market benchmarks, and a pitch deck that must all cite the same numbers. Because workstreams now share outputs and dependencies, Atlas brings in **Helm** to coordinate **Forge**, **Ledger**, **Scout**, and **Prism** with `WORKSTREAMS.md` and file-based `HANDOFF-*.md` manifests.

### Scenario D — Post-Approval Substantive Edit & Targeted Recheck
Helm submits the assembled package (`v1.0`) to **Gauge**, who approves it (`STATUS: APPROVED` for `v1.0`). **Vex** then runs a red-team pass and catches a missing peak-tariff assumption that changes the payback calculation. **Ledger** and **Prism** update the model and slides (`v1.1`). Because a substantive edit occurred after `v1.0` approval, Helm triggers a **targeted recheck** with **Gauge** covering only the modified files and affected criteria before Atlas delivers `v1.1`.

### Scenario E — Lightweight Post-Delivery Quick Fix
A week later, the user asks Atlas to update a building count from 4 to 5 in the executive summary and fix a typo on Slide 1. Atlas reads `BRIEF.md`, performs the bounded fix directly, runs a quick self-check, logs the update in `BRIEF.md`, and returns the result—without reactivating Helm or restarting a full coordination run.

---

## 5. Core Requirements

### R1. Start
- Atlas captures the user's **goal**, **constraints** (including must-preserve facts/numbers), and **definition of done**.
- For work that needs continuity beyond an ephemeral one-off reply, Atlas creates a lightweight project folder (`projects/<YYYY-MM-DD>-<slug>/`) with `BRIEF.md` as its durable project record.
- Atlas takes the **first useful step** immediately (either executing a bounded first artifact directly or dispatching a specialist) rather than stalling on unnecessary ceremony.

### R2. Resume
- When resuming an existing project, Atlas reads `BRIEF.md` (and any referenced artifacts/QA reports) to recover the goal, constraints, decisions, current status, and next action.
- Atlas continues directly from the next useful action using the same project record—never repeating intake or creating a duplicate project folder.

### R3. Execute
- Atlas may perform **bounded work directly** at any point in a project's lifecycle (initial framing, small synthesis, routine edits, quick fixes).
- Atlas brings in **specialists** (`Compass`, `Scout`, `Forge`, `Ledger`, `Quill`, `Prism`, `Relay`, or `Grunts 1–3`) whenever specialized expertise, independent judgment, or parallel execution adds value.
- Atlas avoids becoming a bottleneck on deep or parallel specialist work, delegating cleanly when specialist depth or concurrency is warranted.

### R4. Coordinate
- **Helm** owns coordination whenever a project phase has **dependent workstreams, shared outputs, or integration needs** across multiple agents.
- Formal execution plans (`WORKSTREAMS.md`), live coordination digests (`STATUS.md`), and file-based handoff manifests (`handoffs/HANDOFF-*.md`) are used proportionally—whenever they help agents or humans pick up, coordinate, or verify work (and always when quantitative figures or multi-agent dependencies must be preserved).
- Helm syncs milestone outcomes, decisions, and next actions back into `BRIEF.md` when handing control back to Atlas.

### R5. Review
- **Proportional QA:** Use a **self-check** for routine, bounded, low-risk work; use **Gauge** for independent review when warranted (multi-workstream deliverables, complex engineering/financial builds, or high-stakes outputs).
- **Version-Bound Approval:** Gauge's `STATUS: APPROVED` verdict applies strictly to the **exact deliverable version** reviewed (identified by version label, file list, and timestamp or commit hash).
- **Post-Approval Targeted Recheck:** If **Vex** or any other agent makes a **substantive edit** after Gauge's approval (changing logic, numbers, claims, code behavior, or structure), Gauge MUST perform a **targeted recheck** of the modified files and affected acceptance criteria before delivery.
- **Review Limits & Escalation Preserved:** Retain the existing circuit-breaker caps (**max 3 rounds** for focused/single-workstream QA, **max 4 rounds** for coordinated multi-workstream QA, or **2 consecutive rounds** with the same unresolved blocker → `STATUS: ESCALATE_CIRCUIT_BREAKER` to Atlas/user).

---

## 6. Shared Behaviors & Operating Rules

1. **Fluid Workflow Switching:** Atlas can combine and switch between Start, Resume, Execute, Coordinate, and Review within the same project without resetting context.
2. **One Durable Source of Project State (`BRIEF.md`):** Every active project maintains `BRIEF.md` as its single durable record containing: Goal & Context, Constraints & Must-Preserve Facts/Numbers, Definition of Done, Decisions Log, Current Status & Next Action, and (as needed) Active Staffing & Deliverable Paths. Existing templates (`WORKSTREAMS.md`, `HANDOFF.md`, `STATUS.md`, `QA-REVIEW.md`) are reused proportionally when coordination, handoffs, or independent QA are active.
3. **Consequence-Based Autonomy:** Proceed autonomously with routine, reversible work. Pause for user input **only** when a consequential decision is required (e.g., major scope/direction pivot, ambiguous strategic trade-off) or an external/destructive action needs authorization (deployments, external repo pushes, emails, production changes). **Agent count alone never triggers an approval pause.**
4. **Roster Preservation & Proportionality:** Retain all 14 firm roles and the cross-vendor model matrix; scale staffing, formal handoffs, and independent QA proportionally to the current request.
5. **No Conflicting v2 Tier Rules:** Active prompts, templates, architecture docs, and playbooks must not contain rigid `Tier 0 / Tier 1 / Tier 2` classification rules, agent-count approval triggers, or blanket bans preventing Atlas from doing bounded work on larger projects.

---

## 7. Acceptance Criteria

1. **AC-1 (Solo Start):** A new project can start with Atlas alone and produce a useful first artifact or action, recording project state in `BRIEF.md`.
2. **AC-2 (Stateless-to-Stateful Resume):** A later session can resume from existing project files (`BRIEF.md` and referenced artifacts) and identify the next action without repeating intake.
3. **AC-3 (Progressive Scaling):** Atlas can bring in Forge for a focused engineering task, then bring in Helm when workstreams need coordination, all within the same project.
4. **AC-4 (Bounded Quick Fix):** Atlas can make a later quick fix on that same project without restarting the full coordination workflow.
5. **AC-5 (Post-Approval Targeted Recheck):** A substantive edit after Gauge approval triggers a targeted Gauge recheck of the affected criteria before delivery.

---

## 8. Migration & Validation Plan

1. **Specification:** Author this standalone `PRD.md`.
2. **Kit Alignment:** Update `README.md`, `ARCHITECTURE.md`, `ROSTER_AND_MODELS.md`, all agent prompts (`agents/*.md`), templates (`templates/*.md`), `firm-memory/correction-log.md`, and playbooks (`firm-memory/playbooks/*.md`) to implement v3 and remove conflicting v2 tier rules.
3. **Worked Example & Walkthrough:** Add `examples/worked-example-v3.md` tracing a single project end-to-end through AC-1 through AC-5, verifying that every transition has a clear owner, workflow mode, state update, and next action.
4. **Verification Audit:** Scan active instructions for any lingering v2 tier rules or contradictions, and report validation scope (document walkthrough vs. live Orca run).
