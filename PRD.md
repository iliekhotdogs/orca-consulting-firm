# Product Requirements Document — Orca Consulting Firm v3

**Build v3 as a runnable Orca workflow.** A user should be able to open Atlas, describe what they want done, and get useful work back. When they return in a fresh session, Atlas should resume the same project from its files.

## 1. Product goal

Make Orca Consulting Firm useful across the lifetime of a project. The same entry point should support starting an idea, building it, picking it back up, coordinating several workstreams, reviewing an output, and making a quick fix later.

V2 documents a consulting process through role prompts, templates, and fixed engagement tiers. V3 must connect those pieces to Orca’s actual dispatch, handoff, and completion mechanisms. A prompt collection and a worked example alone do not satisfy the launch criteria.

## 2. User experience

The user speaks to **Atlas** in plain language. They can name a project, point to its folder, or describe a new goal. Atlas identifies the project when the context is clear and selects the workflow for the current request. The user can specify a workflow or ask Atlas to change course at any time.

| Workflow | Example request | Required behavior |
|---|---|---|
| **Start** | “Build me a small tool to compare hackathon ideas.” | Capture the goal, constraints, and definition of done. Create a project record if the work needs continuity. Take the first useful step and show the result. |
| **Resume** | “Pick up the hackathon tool.” | Read project state and current artifacts. Recover the next actionable task and continue. Ask a focused question if multiple projects match and the choice affects the work. |
| **Execute** | “Fix the scoring formula.” | Atlas can do bounded work directly, including on a larger project. It can delegate a focused task to a specialist and verify the result. |
| **Coordinate** | “Build the import flow and results screen in parallel.” | Bring in Helm when workstreams need shared decisions, dependency management, or integration. Assign owners and outputs, dispatch independent work concurrently, and assemble the result. |
| **Review** | “Check this before I submit it.” | Match verification to the task. Use available tests, builds, or source checks. Use Gauge when independent judgment matters and Vex when the strategy or assumptions warrant a challenge. |

Workflows can be combined. A single request can resume a project, execute a fix, and verify it. Agent count alone never changes the workflow or triggers an approval pause. Atlas continues routine authorized work and pauses for consequential choices or actions that require authorization.

## 3. Functional requirements

| ID | Requirement |
|---|---|
| **FR-1 — Runnable entry point** | Ship an installable Orca entry point with setup and launch instructions for a supported Orca version. From a fresh workspace, a user must be able to invoke Atlas with a natural-language request. Atlas must be able to perform work directly and dispatch at least one delegated task through Orca. |
| **FR-2 — Durable project state** | Give each continuing project a stable ID and workspace path. Maintain a canonical project record with the goal, acceptance criteria, decisions, task state, blockers, artifact locations, and next action. Keep agent output and review evidence alongside the record. Update it at meaningful transitions so a fresh session can resume from disk. |
| **FR-3 — Delegation and integration** | Each delegated task carries an ID, owner, inputs, expected output, and completion criteria. Record the Orca run or task ID when available. For parallel work, assign ownership of shared files before dispatch and name who integrates the outputs. A handoff must point to an inspectable result or state the blocker. |
| **FR-4 — Verification and delivery** | Record the checks run and their results. When Gauge is used, bind approval to an identifiable artifact version, such as a commit or file digest. Changes after approval invalidate that approval for the affected artifacts until the relevant criteria are rechecked. A blocking defect routes back to an owner. Repeated failures or an exhausted review allowance surface the unresolved issue to Atlas. |
| **FR-5 — Recovery** | If a worker fails, times out, or returns an incomplete handoff, preserve completed outputs and record the failed attempt. The coordinator must be able to retry or reassign the affected task and continue dependent work once its inputs are ready. Before relaunching interrupted work, reconcile it with Orca’s reported status when available. |
| **FR-6 — User visibility** | Give the user a concise status when a milestone lands, a blocker affects delivery, or a decision is needed. At delivery, link the usable outputs, summarize what was verified, and name any remaining blockers. |

## 4. Scope and release deliverables

V3 ships the Atlas entry point, Helm and Gauge integration, the existing specialist roster, workflow selection rules, project-state and handoff formats, and setup instructions. Update the active prompts and templates to remove conflicting v2 tier rules. Existing v2 project folders should be resumable from their available briefs, status files, and artifacts, with missing information surfaced only when it affects progress.

V3 uses Orca’s supported runtime for dispatch and coordination. A separate orchestration service, a dashboard, and new model subscriptions are outside this release. Verify which Orca interfaces the target version actually exposes before choosing the implementation. Any workflow that requires manual steps must identify them in the setup instructions and demonstrate them in the live test.

## 5. Release acceptance tests

Run these scenarios in Orca against a fresh installation. Keep the resulting project files, run IDs where available, and verification results as release evidence.

1. **Start and resume.** Ask Atlas to start an idea-scoring tool. Confirm it produces a first working artifact. Open a fresh session and ask it to continue. Confirm it uses the same project record and advances the work without repeating intake.
2. **Delegate and coordinate.** Ask Atlas to delegate a focused engineering task, then launch two independent workstreams on that same project. Confirm the delegated task returns an inspectable output, the independent work runs concurrently, and integration waits for required inputs.
3. **Verify the shipped version.** Ask Gauge to review a deliverable with a known defect. Confirm the defect reaches its owner, is fixed, and gets rechecked. Change an already approved artifact and confirm the affected criteria are checked again before delivery.
4. **Recover from failure.** Interrupt one worker after another workstream has completed. Resume in a fresh session. Confirm the completed output is reused and only the unfinished work is retried or reassigned.
5. **Scale back to a quick fix.** Ask Atlas to fix one label in the same project. Confirm it makes the edit, checks the affected output, and updates project state without launching a coordination run.

**V3 is ready when all five scenarios pass in a live Orca run and another user can reproduce the setup from the repository instructions.**
