# PRD: v6 Remediation — Restart-Safe Delivery

**Base:** `main` at `03ab4f9` (v6: native `atlas wave`, file-based work orders, persisted launch intents, exact-ID recovery).
**Branch:** `fix/v6-remediation`.
**Goal:** An approved brief reaches a verified local candidate, and Atlas stops. That has to hold even when Atlas misses a wake or restarts partway through. No duplicate starts, no repeated merges, no reruns of verified checks, and no routine owner nudges.

Normative rules stay in [`RULES.md`](../RULES.md). This document defines scope, design, and acceptance for this change set.

## 1. Evidence baseline

| Fact | Source |
| --- | --- |
| One live happy path: 7 workers, 4 in parallel, about 14 min, zero owner interventions | [`PILOT.md`](../PILOT.md) |
| 88 offline tests and `atlas bots lint` pass on `03ab4f9` | Local run |
| `templates/FISHBONE.json` fails `fishbone lint` (two titles contain `and`) | Reproduced |
| `atlas dispatch --dry-run` writes `.atlas/receipts/*.json` | Reproduced |
| Small CLI route creates `.atlas/metrics.jsonl` plus a lock file but reports `files_created: 0` | Reproduced |
| The installer symlinks the CLI but copies skill assets; `doctor` has no parity check | Code read |
| `check-ci` reads check runs and legacy protection only. It treats an API error on the protection read as "no required checks" | Code read |
| `bench` runs the same commands in both modes and writes made-up dispatch and file counts into workspace metrics | Code read |
| On native Windows, `atlas_io` imports `fcntl` unconditionally | Code read |

Not proven yet: recovery from a missed `worker_done` wake or a coordinator restart. That is the release gate for this change set (§3).

## 2. Scope

**In scope (this branch):**

1. **Restart-safe integration.** Covers R1–R6 below.
2. **Reproduced defects.** Template lint failure, writes during dry-run, Small-route side effects, installer parity.
3. **Candidate-bound approval and attempt-bound evidence.**
4. **CI evidence correctness.** Read rulesets and legacy protection together, keep the source identity of each required check, include commit statuses, and fail closed on authorization errors.
5. **Running the CLI and offline suite on Windows.** Cross-platform locking, a `.cmd` launcher, a Python installer, UTF-8 subprocess I/O, test fakes that work on Windows, and a CI matrix for macOS, Linux, and Windows.

**Out of scope (separate changes, each needing its own acceptance evidence):**

- Roster consolidation, or moving Quill to optional.
- Migrating config from YAML to JSON.
- Repo-relative Fishbone outputs. Code paths stay in work orders, as the pilot did.
- Live Orca coverage on paired or remote hosts. This branch covers `--environment local` only.
- Removing the legacy `atlas dispatch` and `atlas coordinate` paths.

## 3. Release gate: restart and missed-wake recovery

### R1. Positive lifecycle evidence only

Absence from `worker-list` never counts as proof of exit. That listing is scoped to one run and paginated, and a completed task can still own a live terminal. A title match like `FB-01 [atlas:<request>]` is only a lookup hint. Every state-changing decision needs the exact recorded identity (run, task, dispatch) confirmed by `worker-show`, plus the lifecycle facts listed here:

| Action | Required evidence |
| --- | --- |
| Retry | `dispatch.status ∈ {failed, stopped}` and `liveness = exited` (unchanged from v6) |
| Integrate (merge + close) | `dispatch.status = completed` and `outcome = succeeded` on the exact recorded dispatch |
| Clean up the worktree | Integration recorded, the worker SHA is an ancestor of `HEAD`, and `liveness = exited` |

Anything else becomes a blocker attached to that job. Other jobs keep moving.

### R2. Durable integration ledger (`atlas integrate`)

`atlas integrate <project> <FB-ID> [--ref <branch|sha>]` is the one wake handler for a finished job. It runs under the wave ledger lock and records each step before it acts:

1. **Observe.** Resolve the recorded attempt with the v6 `recover_dispatch` path. Require R1 "integrate" evidence.
2. **Pin.** For an isolated job, resolve the worker's commit to a full SHA. Use `integration.worker_sha` if it is already recorded, otherwise `--ref`, otherwise the worker worktree recorded at launch. Require the recorded `base_sha` to be an ancestor of that commit. Save `integration = {state: "pinned", worker_sha}` before touching Git.
3. **Merge.** If `worker_sha` is already an ancestor of `HEAD`, skip the merge and record `merged_by: "already-ancestor"`. Otherwise require the checkout to be clean (apart from `.atlas/`) and run `git merge --no-ff <worker_sha>`. Merge the SHA, never the branch name, so commits added to the branch later cannot get in. Save `state: "merged"` with `merge_commit`.
4. **Close.** If Fishbone already shows the job `VERIFIED`, skip. Otherwise run the mechanical `fishbone close`. No check commands run. Save `state: "closed"`.

Replaying any step is a no-op. A crash between merge and the ledger save gets detected on replay through the ancestor test. A crash between close and the ledger save gets detected through the Fishbone receipt.

### R3. Sweep on every wake (`atlas resume`)

`atlas resume <project>` is idempotent, and Atlas runs it on every wake and every restart instead of handling one job at a time. For each job in the ledger, it observes the native state, integrates every completed job not yet `VERIFIED` (under R1 and R2), and then runs `atlas wave` for jobs that just became READY. A missed wake for job A therefore gets recovered on the next wake for any job, or on restart. Jobs that need a ref Atlas cannot find stay blocked with a single clear instruction.

Residual risk, stated plainly: if the *last* wake is missed and nothing restarts Atlas, nothing runs `resume`. The owner's "resume" or a scheduler-driven `atlas resume` covers that. It is not routine.

### R4. Base pinning and isolation

At launch, each isolated Forge job records `base_sha = git rev-parse HEAD` and `isolated: true`. The proven `--base-branch <name>` launch argument stays as it is. Integration checks the pinned base (R2.2), so a moved branch cannot quietly change what gets merged.

`--worktree path:<repo>` picks a checkout. It does **not** make anything read-only. Permission profiles in `bots/*.yaml` are guidance unless a launch reports enforcement. Native Antigravity and Codex starts record `unenforced: [tools, mcp]`. Hardened permission claims are tested separately (legacy `coordinate` path, R-11) and are not claimed here.

### R5. Concurrency is a total active limit

`MAX_WAVE = 4` caps **total active attempts**, not each batch. An active attempt is one recorded for a job that is not `VERIFIED`, not `not_started`, and not observed `completed`/`succeeded`. `atlas wave` starts at most `4 − active` jobs.

### R6. Reviewer independence is per vendor, not per agent label

Vendor comes from the model ID first and the agent second. Examples: `gpt-*`/`codex` → `openai`, `claude-*`/`sonnet`/`opus`/`haiku` → `anthropic`, `gemini-*` → `google`, and agent `antigravity` with no model → `google`. Gauge's author set is the vendors of every recorded attempt it `needs`. The reviewer is the first candidate whose vendor is outside that set, tried in this order:

1. Gauge's profile default (`antigravity` + `review-xvendor`)
2. `codex`
3. `claude` (only if `models.yaml` maps the tier)

With mixed authors, the reviewer must differ from all of them. If no candidate is independent, Gauge is **not started**. The job is skipped with `no independent reviewer vendor (authors: …); create an owner gate`. Same-vendor review never happens silently.

### Restart acceptance (offline, fake Orca, real Git)

- **RG-1.** Kill Atlas after Orca accepts a launch but before the ledger records the dispatch. On restart: zero duplicate starts, and the attempt is recovered by request ID or title.
- **RG-2.** Kill Atlas after the local merge succeeds but before the integration and Fishbone receipts are saved. On replay of `integrate`: zero repeated merges (merge commit count unchanged), zero check commands run, and the job ends `VERIFIED`.
- **RG-3.** Missed wake. Two jobs finish, and Atlas gets only the wake for the second. One `atlas resume` integrates both and starts the newly READY dependent job exactly once. A second `resume` starts nothing.
- **RG-4.** A job with `waiting_on` (a release gate) stays `BLOCKED` while independent and dependent local jobs keep advancing through `resume`.
- **RG-5.** A worker still live (`completed` task, `liveness = live`) is integrated but **not** cleaned up. A worker missing from `worker-list` is never treated as exited.
- **RG-6.** With 3 active attempts, a wave with 3 READY jobs starts exactly 1.
- **RG-7.** Gauge reviewing mixed `google` + `openai` authors picks `anthropic` when it is mapped, and is skipped with a blocker reason when it is not.

Live acceptance (passed 2026-12-05 on Orca `1.4.284`, `run_5e90388440e4` — see [`PILOT.md`](../PILOT.md)): recorded `0` duplicate starts / `0` repeated merges / `0` rerun checks / `0` routine owner nudges, and verified `RG-2`, `RG-3`, `RG-5`, and `RG-7` live.

## 4. Reproduced defects

| ID | Fix | Acceptance |
| --- | --- | --- |
| D-1 | `templates/FISHBONE.json` titles get one outcome each, with no `and` | A test lints the stock template, paired with a filled `templates/BRIEF.md` |
| D-2 | `dispatch --dry-run` writes no receipt and no metrics. Generated preview files under `.atlas/gen/` stay | `.atlas/receipts/` is absent after a dry run |
| D-3 | The Small route writes nothing | Workspace is byte-identical before and after `atlas "<small request>"` |
| D-4 | The installer is one Python script (`install.py`) with thin `install.sh` and `install.ps1` wrappers. Skill assets are **symlinked** to the kit (Windows: junction or copy fallback, plus a `VERSION` stamp). `atlas doctor` reports kit/skill parity | Editing `RULES.md` in the kit shows up in the installed skill. A diverged copy makes `doctor` report `PARITY: DRIFT` |

## 5. Candidate-bound approval and attempt-bound evidence

- **Approval.** Ordinary (non-R-11) approval is `qa/REVIEW-round-N.md` with `- **Verdict:** APPROVED` and `- **Candidate:** <40-hex commit>`. `atlas approval <project>` passes only when the latest round is `APPROVED`, its candidate equals the current `HEAD` exactly, and the worktree is clean apart from `.atlas/`. Yesterday's verdict cannot approve today's edits. Full SHA manifests stay R-11-only.
- **Evidence.** The Fishbone receipt fingerprint already binds the job definition (including `check`), AC text, prerequisite proofs, and digests of outputs, handoff, and evidence. It now also binds the **attempt** (the recorded dispatch ID from the wave ledger) when one exists. A retry makes the old receipt `STALE`.

## 6. CI evidence

`atlas check-ci --repo R --commit SHA --branch B --candidate SHA`:

- Required checks come from **both** `GET /repos/R/rules/branches/B` (rulesets, `required_status_checks` rules) and `GET /repos/R/branches/B/protection/required_status_checks` (legacy). Each requirement keeps `{context, integration_id, source}`.
- Observed results come from **both** `/commits/SHA/check-runs` (with `app.id`) and `/commits/SHA/status` (`statuses[]`). Each result keeps its source.
- A requirement with an `integration_id` matches only a result from that app. When several results share a name, the newest from the matching source wins, and any matching failure blocks.
- A 401/403 from either requirement source is `UNKNOWN_REQUIRED_CHECKS` (exit 2). `--allow-unprotected` applies **only** when both sources positively report no requirements (404 or an empty list). Authorization errors stay unknown.
- `ready_to_merge` stays separate from `merge_authorized` (always `false`).

## 7. Running on Windows

| Area | Change |
| --- | --- |
| Locking | `atlas_io.file_lock` uses `fcntl.flock` on POSIX and `msvcrt.locking` (with retry) on Windows. `os.replace` retries briefly on `PermissionError` |
| Launch | `bin/atlas.cmd` runs `py -3` or `python` against `bin/atlas` |
| Install | `install.py` / `uninstall.py` with no POSIX tools. Puts `atlas.cmd` in `%USERPROFILE%\.local\bin` on Windows |
| Subprocess I/O | `encoding="utf-8", errors="replace"` on every text-mode `subprocess.run` that reads Git, Orca, or gh output |
| Tests | Shared `tests/fakebin.py` writes a fake as `name` + chmod on POSIX, or `name.py` + `name.cmd` on Windows. `PATH` joins use `os.pathsep` |
| CI | `.github/workflows/ci.yml` runs `bots lint`, `fishbone lint` on the template, and the offline suite on `ubuntu-latest`, `macos-latest`, and `windows-latest` (Python 3.9 and 3.12) |

Live Orca on Windows, local or paired, is tracked separately and not claimed by this branch.

## 8. Documentation changes

- `RULES.md` R-06/R-13: wake handling is `atlas resume`. Merge only through `atlas integrate`. The concurrency limit is a total active limit.
- `RULES.md` R-07: reviewer independence by vendor (R6).
- `RULES.md` R-10: approval binds to the exact candidate commit.
- `skills/atlas/SKILL.md`: loop steps 5, 6, and 8 use `resume` / `integrate` / `cleanup`.
- `templates/HANDOFF.md`: `Commit:` line for isolated jobs. `templates/QA-REVIEW.md`: `Candidate:` line.
