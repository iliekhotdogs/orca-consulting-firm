# Orca Consulting Firm v3 — Live Release Acceptance Report

- **Date:** 2026-12-02
- **Validation Type:** **Live Orca Run** (executed end-to-end against a fresh installation)
- **Orca Version:** `1.4.284` (`state=ready`, `reachable=True`, runtime `e7f64f5c-bf88-4f39-b616-0d946c8b884b`)
- **Fresh Installation Verified:** `./install.sh` linked `~/.local/bin/atlas`, installed `~/.agents/skills/atlas/SKILL.md`, and passed `atlas doctor`.
- **Test Project:** `projects/2026-12-02-idea-scorer/` (same project carried through all 5 scenarios)

---

## Summary of Results (5 / 5 Passed)

| # | Scenario (`PRD.md` §5) | Orca Run ID | Task ID(s) | Dispatch ID(s) & Agent | Result | Evidence |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1A** | **Start** (Atlas solo) | `run_a37086e13b6c` | `task_a6297f7084fb` | `ctx_2d817e22cb60` (`claude`) | **PASS** | Created `projects/2026-12-02-idea-scorer/BRIEF.md` and working `artifacts/scorer.py` (`python3 artifacts/scorer.py --test` → `smoke test OK`) |
| **1B** | **Resume** (Fresh session) | `run_a37086e13b6c` | `task_be15192d5109` | `ctx_99eda9e25a0c` (`claude`) | **PASS** | Fresh session read `BRIEF.md` without repeating intake, added `artifacts/sample_ideas.json`, verified rankings (`7.60 / 7.10 / 6.30`), and updated `BRIEF.md` |
| **2** | **Delegate & Coordinate** (Focused Forge + 2 concurrent workstreams + dependent integration) | `run_bcb1394fb47a` | `task_b06cda03779c` (`T-2A`), `task_55f8bc1e73f1` (`T-2B`), `task_07f6277f6cbf` (`T-2C`), `task_80e8eba5a6b2` (`T-2D`, `--deps`) | `ctx_f9364595a02f`, `ctx_b9c3097fa068`, `ctx_6aaba8b5b78d`, `ctx_7710178cddf5` (`claude`) | **PASS** | `T-2A/B/C` ran concurrently with exclusive file ownership and produced `HANDOFF-01/02/03`; `T-2D` stayed `pending` until all 3 settled, then produced `FINAL_DELIVERABLE/idea_cli.py` + `HANDOFF-04-integration.md` |
| **3** | **Verify Shipped Version** (Known defect → fix → digest-bound `APPROVED` → post-approval edit → targeted recheck) | `run_bcb1394fb47a` | `task_42ca7ecec233` (Gauge R1), `task_373c84a259ad` (Quill fix), `task_c752185b6073` (Gauge R2), `task_dfa60508b5ac` (Gauge R3) | `ctx_93c37c224f45` (`codex`), `ctx_bee307114393` (`claude`), `ctx_ad9c59aecf84` (`codex`), `ctx_b8825db027dd` (`codex`) | **PASS** | Gauge R1 caught `7.50` vs `7.60` defect (`CHANGES_REQUIRED`); Quill fixed line 4; Gauge R2 bound `APPROVED` (`v1.0`) to SHA-256 digests (`atlas verify-approval` → `VALID`); post-approval edit caused `atlas verify-approval` → `INVALIDATED`; Gauge R3 Targeted Recheck approved `v1.1` (`atlas verify-approval` → `VALID`) |
| **4** | **Recover From Failure** (Interrupt worker after sibling completes, reconcile, retry only unfinished) | `run_410d6d395e40` | `task_1848eb57e895` (`T-4A`), `task_d1a3d8950321` (`T-4B`) | `ctx_303c12413a7e` (`claude`, succeeded); `ctx_7ce62b3e1b4b` (`codex`, **stopped** via `worker-stop`); `ctx_542b7ce7ad06` (`claude`, `--retry-of ctx_7ce62b3e1b4b`, succeeded) | **PASS** | `T-4A` completed (`artifacts/export_csv.py`, `artifacts/ranked_export.csv`, `HANDOFF-06-csv.md`); `T-4B` was interrupted (`state: stopped`, `liveness: exited`); Orca reconciliation (`task-list` + `worker-list`) confirmed `T-4A` preserved and `T-4B` blocked; retried only `T-4B` (`ctx_542b7ce7ad06`) which succeeded (`artifacts/export_report.py`, `artifacts/summary_stats.json`, `HANDOFF-07-report.md`) |
| **5** | **Scale Back to Quick Fix** (Atlas bounded edit without coordination run) | `run_410d6d395e40` | `task_96b707da7217` | `ctx_a9f96b3baca0` (`claude`) | **PASS** | Atlas edited `artifacts/formatter.py` (`Hackathon Idea Leaderboard` → `Hackathon Pitch Leaderboard`), verified `FINAL_DELIVERABLE/idea_cli.py` output (`# Hackathon Pitch Leaderboard`, `7.60 / 7.10 / 6.30`), and updated `BRIEF.md` directly with zero Helm/coordination run |

---

## Key Runtime Findings (Orca `1.4.284`)
1. **Worktree Resolution:** `orca orchestration worker-start --worktree path:<dir>` requires `<dir>` to match a workspace registered in Orca (`orca repo list --json`). `bin/atlas` automatically resolves the deepest registered parent workspace for `--worktree` while keeping project files scoped to `--workspace`.
2. **Cross-Vendor Independent QA:** Running `Gauge` on `codex` while authors (`Atlas`, `Forge`, `Quill`) ran on `claude` worked seamlessly in the same Orca Run (`run_bcb1394fb47a`), catching the deliberate `7.50` vs `7.60` defect on the first pass.
3. **Mechanical Approval Verification:** `bin/atlas digest` + `bin/atlas verify-approval` reliably detected the post-approval modification to `FINAL_DELIVERABLE/summary.md` (`INVALIDATED`, exit 2) and confirmed re-approval after Gauge Round 3 (`VALID`, exit 0).
