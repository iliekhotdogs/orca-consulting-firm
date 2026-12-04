# Unattended Progression Evidence Guide

> **Legacy (v5).** v6 runs jobs through `atlas wave` and native worker wakes (RULES R-05–R-08). Use `atlas coordinate` and this guide only when RULES R-11 calls for hardened proof.

This guide defines what a progression record can establish and what must remain blocked. Normative workflow rules remain in [`../RULES.md`](../RULES.md); this document records the evidence boundary for the first unattended-progression increment.

## Evidence classes

| Evidence | Can establish | Cannot establish by itself |
| --- | --- | --- |
| Offline repository evidence | A local artifact exists; a deterministic command produced the recorded result; persisted state can be read after process restart | That an Orca worker ran, settled, or was observed by a live runtime |
| Live Orca evidence | The named task/worker was observed in the runtime and reached the recorded settlement state | That a different task, project, or candidate is verified |
| Candidate-bound approval or CI result | The exact candidate named in the record was reviewed or passed the reported checks | Approval or CI status for a later/different candidate |

Records should identify the task/project and candidate they concern, name the evidence source, and state the observed result. A missing or ambiguous identity is not a match. A candidate change requires fresh candidate-bound review and checks before that candidate can pass those gates.

## Progression rules

1. Resume from persisted state and exact identifiers. Do not infer identity from a similar title, nearby project, or latest-looking artifact.
2. Reuse a completed step only when its required evidence is present, valid, and bound to the current task/project/candidate.
3. Treat unavailable live runtime facts as `unverified` or `pending`. Offline evidence may support local readiness but cannot stand in for live worker settlement or live Scout/Gauge behavior.
4. Keep blockers attached to the step that needs the missing evidence. Do not turn a blocked step into a successful completion receipt.
5. Passing approval and CI gates may set readiness, but never grants permission to push, merge, or deploy.

## Coordinator setup and operation

`atlas coordinate {tick,watch,status,cancel,attest} PROJECT_DIR` is opt-in. `tick` advances one safe step; `watch --interval N` repeats supervision at the requested interval. Either can be run locally under supervision, or `tick` can be invoked repeatedly by an operator scheduler. Progress does not require the originating chat session to stay open.

Every job requires an enforced tool and MCP scope. `atlas coordinate` rejects the whole board during validation if any role lacks that scope and lists each affected job before contacting Orca or recording an attempt. Run the Antigravity roles (Scout, Quill, Gauge, and Vex) as native Orca workers through `atlas wave`. Direct `atlas dispatch` also starts them natively and reports `unenforced: ["tools", "mcp"]` in its receipt.

1. Install from the candidate checkout with `./install.sh`, or run its `bin/atlas` directly. Run `atlas doctor` and `atlas bots lint`. Register the target Git workspace in local Orca and verify that its provider is already trusted and configured for noninteractive scoped launch.
2. Use `atlas init` and [Fishbone](fishbone.md) to prepare and lint the approved brief and board under the target workspace's `projects/`. Give each native task a work order with the exact candidate, project-relative output paths, Fishbone handoff, and check evidence. The worker must report completion through native Orca orchestration. Room messages are optional.
3. Create a fresh local Orca run and a native task for every job, using the returned IDs. Fishbone controls the dependency graph for this mode. An example with a single job follows.

```bash
orca orchestration run-create --environment local --objective "Verify the approved example" --json
orca orchestration task-create --environment local --run "$run_id" \
  --task-title FB-01 --spec-file "$work_order" --json
```

Save the actual IDs and full candidate SHA in the project's `COORDINATOR.json`.

```json
{
  "run_id": "run_replace_me",
  "candidate": "0123456789abcdef0123456789abcdef01234567",
  "tasks": {"FB-01": "task_replace_me"}
}
```

Coordinator state lives in `projects/<project-id>/.atlas/coordinator.json`. The task binding and approved plan are fixed once state is saved. Use a new project for a changed plan or candidate. The initial executor checks that workspace HEAD equals the bound candidate and that files outside the project and `.atlas` are clean. Use a dedicated checkout. Jobs write their deliverables and evidence under the project without changing the checkout's candidate.

Jobs may declare required `local_checks`, `independent_approval`, `live_acceptance`, and `owner_authorization` gates. `atlas coordinate attest PROJECT_DIR KIND --candidate SHA --evidence PROJECT_RELATIVE_PATH` records an explicit operator attestation and hashes the referenced evidence. The evidence path must remain within the project. Attestation is explicit evidence, not an automatic inference from a local test or an unrelated approval record.

Start `atlas coordinate watch "$project" --interval 5` in a terminal or a supervisor independent of the initiating chat. A fresh invocation resumes from the same state. Run `atlas coordinate status "$project" --json` for the last observed task and worker state, gate blockers and Fishbone verification. Run `atlas coordinate cancel "$project"` to stop scheduling and request stop of exact owned workers. A watch or tick keeps cancellation pending until Orca confirms exit. If a stop outcome cannot be verified, inspect that dispatch in Orca. Interrupting the watch process pauses ticks while leaving native tasks and state available for recovery.

The initial executor is serial and uses scoped native jobs. It adopts a worker only when its native identity matches the recorded dispatch or terminal. It requires a completed native task, durable worker success, proven exit, and fresh Fishbone handoff and check evidence before closing the job. Ambiguous effects block a new dispatch and leave the recorded IDs available for inspection. Workspace-chat attempts and unscoped launches are outside this increment.

## First-draft validation boundary

The first increment verifies Fishbone jobs. Project outcome assembly, automatic review capture and settlement for read-only Gauge, and the final delivery summary still need their own acceptance checks. A v5 Scout preflight reached a workspace trust prompt before attachment, leaving Scout's permitted and denied actions unverified. Live handoff recovery and fresh-clone unattended delivery remain unverified. Offline tests establish only the behavior they exercise.

When recording validation, report the command or runtime action, exact task/project/candidate identifiers, observed output or state, and whether the evidence is offline or live. Preserve failures and blockers as evidence too.
