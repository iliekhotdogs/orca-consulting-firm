import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from test_v4_regressions import run_atlas, write_review


class TestFishbone(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)
        init = run_atlas(
            "init", "ranking", "--workspace", str(self.workspace), "--route", "Big",
            "--goal", "Reviewable ranking", "--ac", "Deterministic ordering",
            "--ac", "Readable output", "--json",
        )
        self.assertEqual(init.returncode, 0, init.stderr)
        self.project = Path(json.loads(init.stdout)["project_dir"])
        self.plan = {
            "outcome": "Readers can verify the ranking",
            "outcome_check": "Review the ranking from a fresh folder",
            "jobs": [
                self.job("FB-01", "artifacts/rules.md", "AC-01"),
                self.job("FB-02", "artifacts/guide.md", "AC-02"),
                self.job("FB-03", "FINAL_DELIVERABLE/report.md", "AC-02", {
                    "FB-01": "Use the scoring rules", "FB-02": "Include the guide",
                }),
            ],
        }
        self.save_plan()

    @staticmethod
    def job(ident, output, ac, needs=None):
        return {
            "id": ident, "title": f"Finish {output}", "owner": "Atlas",
            "needs": needs or {}, "ac": [ac], "outputs": [output], "check": "Read the result",
        }

    def save_plan(self):
        self.write("FISHBONE.json", json.dumps(self.plan))

    def write(self, name, value):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")
        return path

    def fishbone(self, subcommand, *args, code=0):
        result = run_atlas("fishbone", subcommand, str(self.project), *args, "--json")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def work(self, ident, evidence=True):
        job = next(job for job in self.plan["jobs"] if job["id"] == ident)
        output = job["outputs"][0]
        path = self.write(output, f"Output for {ident}\n")
        self.write(
            f"handoffs/HANDOFF-{ident}.md",
            f"- **Workstream / Task ID:** `{ident}`\n- **Status:** `COMPLETE`\n"
            f"## 1. Output Files Produced\n- `{output}`\n"
            "## 3. Verification Performed\n- Replay: PASS\n",
        )
        if evidence:
            self.write(f"verification/evidence/{ident}.md", (
                "Check: Read the result\nObserved: The result matched the fixture\nResult: PASS\n"
            ))
        return path

    def states(self):
        return {row["id"]: row["status"] for row in self.fishbone("show")["jobs"]}

    def test_runs_independent_jobs_and_blocks_integration_until_closed(self):
        self.assertEqual(self.fishbone("show")["next"], "FB-01")
        self.fishbone("ready", "FB-02")
        self.fishbone("ready", "FB-03", code=2)
        self.work("FB-01", evidence=False)
        self.fishbone("close", "FB-01", code=2)
        self.assertEqual(self.states()["FB-03"], "BLOCKED")
        self.work("FB-01")
        self.fishbone("close", "FB-01")
        self.fishbone("ready", "FB-01", code=2)
        self.work("FB-02")
        self.fishbone("close", "FB-02")
        self.fishbone("ready", "FB-03")
        self.work("FB-03")
        self.assertTrue(self.fishbone("close", "FB-03")["complete"])

    def test_handoff_must_declare_its_planned_output(self):
        self.work("FB-01")
        handoff = self.project / "handoffs/HANDOFF-FB-01.md"
        handoff.write_text(
            handoff.read_text(encoding="utf-8").replace("- `artifacts/rules.md`\n", ""),
            encoding="utf-8",
        )
        self.assertIn("No expected or declared output", self.fishbone("close", "FB-01", code=2)["error"])

    def test_changed_prerequisite_requires_rechecking_its_dependents(self):
        first = self.work("FB-01")
        self.fishbone("close", "FB-01")
        for ident in ("FB-02", "FB-03"):
            self.work(ident)
            self.fishbone("close", ident)
        first.write_text("Revised rules\n", encoding="utf-8")
        self.assertEqual(self.states(), {"FB-01": "STALE", "FB-02": "VERIFIED", "FB-03": "BLOCKED"})
        self.assertIn("refresh", self.fishbone("close", "FB-01", code=2)["error"])
        self.write("verification/evidence/FB-01.md", (
            "Check: Read the result\nObserved: The revised rules matched the fixture\nResult: PASS\n"
        ))
        self.fishbone("close", "FB-01")
        self.assertEqual(self.states()["FB-03"], "STALE")
        self.fishbone("close", "FB-03", code=2)

    def test_invalid_plan_fails_before_dispatch(self):
        root, peer, end = self.plan["jobs"]
        root["needs"] = {"FB-03": "consume result"}
        self.save_plan()
        self.assertIn("Circular", self.fishbone("show", code=2)["error"])
        root["needs"] = {"FB-99": "consume result"}
        self.save_plan()
        self.assertIn("unknown jobs", self.fishbone("show", code=2)["error"])
        root["needs"] = {}
        peer["outputs"] = root["outputs"]
        self.save_plan()
        self.assertIn("Overlapping", self.fishbone("show", code=2)["error"])
        peer["outputs"] = ["artifacts/guide.md"]
        peer["ac"] = end["ac"] = ["AC-01"]
        self.save_plan()
        self.assertIn("Unmapped", self.fishbone("show", code=2)["error"])

    def test_decision_wait_does_not_block_independent_job(self):
        self.plan["jobs"][0]["waiting_on"] = "User selects scoring rules"
        self.save_plan()
        self.assertEqual(self.fishbone("show")["next"], "FB-02")
        self.fishbone("ready", "FB-01", code=2)

    def test_approved_final_package_requires_completed_board(self):
        report = self.work("FB-03")
        qa = self.project / "qa"
        qa.mkdir()
        write_review(qa, 1, "APPROVED", {"FINAL_DELIVERABLE/report.md": hashlib.sha256(report.read_bytes()).hexdigest()})

        def approval():
            result = run_atlas("verify-approval", str(self.project), "--json")
            return json.loads(result.stdout)["code"]

        (self.project / "FISHBONE.json").unlink()
        self.assertEqual(approval(), "FISHBONE_INCOMPLETE")
        self.save_plan()
        self.assertEqual(approval(), "FISHBONE_INCOMPLETE")
        for ident in ("FB-01", "FB-02", "FB-03"):
            self.work(ident)
            self.fishbone("close", ident)
        self.assertEqual(approval(), "FISHBONE_OUTCOME_UNVERIFIED")
        self.fishbone("finish", code=2)
        self.write("verification/evidence/FISHBONE-OUTCOME.md", (
            "Check: Review the ranking from a fresh folder\nObserved: Ordered scores and readable output\nResult: PASS\n"
        ))
        receipt = self.fishbone("finish")["outcome_receipt"]
        self.assertEqual(approval(), "FISHBONE_OUTCOME_UNVERIFIED")
        with (qa / "REVIEW-round-1.md").open("a", encoding="utf-8") as report_file:
            report_file.write(f"\n- **Outcome Receipt SHA-256:** `{receipt}`\n")
        self.assertEqual(approval(), "VALID")
        self.plan["outcome_check"] = "Review the fresh output against the reference fixture"
        self.save_plan()
        self.assertEqual(approval(), "FISHBONE_OUTCOME_UNVERIFIED")
        self.assertIn("planned check", self.fishbone("finish", code=2)["error"])
        (self.project / "artifacts" / "rules.md").unlink()
        self.assertEqual(approval(), "FISHBONE_INCOMPLETE")

    def test_reconcile_uses_exact_board_job_and_current_proof(self):
        self.work("FB-01")
        snapshot = self.write("snapshot.json", json.dumps({
            "tasks": [
                {"id": "task_a", "title": "FB-01", "state": "completed"},
                {"id": "task_b", "title": "FB-03", "state": "failed"},
            ],
            "workers": [{"taskId": "task_a", "state": "completed"}],
        }))

        def decisions():
            result = run_atlas("reconcile", str(self.project), "--orca-json", str(snapshot), "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            return {task["task_id"]: task["decision"] for task in json.loads(result.stdout)["tasks"]}

        self.assertEqual(decisions(), {"task_a": "NEEDS_VERIFICATION_OR_RETRY", "task_b": "PENDING_DEPS"})
        self.fishbone("close", "FB-01")
        self.assertEqual(decisions()["task_a"], "REUSE_VERIFIED_OUTPUT")

    def test_active_attempt_blocks_dispatch_and_other_jobs_remain_ready(self):
        snapshot = self.write("snapshot.json", json.dumps({
            "tasks": [{"id": "task_a", "title": "FB-01", "state": "running"}],
            "workers": [{"taskId": "task_a", "state": "running", "dispatchId": "ctx_a"}],
        }))
        state = self.fishbone("ready", "FB-01", "--orca-json", str(snapshot), code=2)
        self.assertIn("active", state["error"])
        self.assertEqual(state["next"], "FB-02")
        self.fishbone("ready", "FB-02", "--orca-json", str(snapshot))

    def test_retry_marker_applies_only_to_its_predecessor(self):
        def reconciliation(dispatch, *extra):
            snapshot = self.write("snapshot.json", json.dumps({
                "tasks": [{"id": "task_a", "title": "FB-01", "state": "failed"}],
                "workers": [{"taskId": "task_a", "state": "failed", "dispatchId": dispatch}],
            }))
            result = run_atlas("reconcile", str(self.project), "--orca-json", str(snapshot), *extra, "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)["tasks"][0]["decision"]

        self.assertEqual(
            reconciliation("ctx_one", "--mark-dispatched", "task_a", "--retry-of", "ctx_one"),
            "ALREADY_SCHEDULED_NO_DUPLICATE",
        )
        self.assertEqual(reconciliation("ctx_two"), "RETRY_ELIGIBLE")
