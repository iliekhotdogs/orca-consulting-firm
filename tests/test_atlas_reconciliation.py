import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import atlas_reconciliation as reconciliation

ATLAS = Path(__file__).resolve().parents[1] / "bin" / "atlas"


def git(repo, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=check,
    )


def commit(repo, files, message):
    for path, contents in files.items():
        (repo / path).write_text(contents)
    git(repo, "add", "--all")
    git(repo, "commit", "-qm", message)


def parallel_changes(repo, left, right, left_check, right_check):
    git(repo, "switch", "-qc", "left", "base")
    commit(repo, {**left, "left.md": "Approved left intent\n"}, "left change")
    git(repo, "switch", "-qc", "right", "base")
    commit(repo, {**right, "right.md": "Approved right intent\n"}, "right change")
    git(repo, "switch", "-qc", "integration", "left")
    return (
        reconciliation.ForgeChange("LEFT", "left", "dispatch-left", "left.md", left_check),
        reconciliation.ForgeChange("RIGHT", "right", "dispatch-right", "right.md", right_check),
    )


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = repo = Path(scratch.name)
        git(repo, "init", "-q", "-b", "base")
        git(repo, "config", "user.name", "Forge Fixture")
        git(repo, "config", "user.email", "fixture@example.test")
        commit(repo, {"config.txt": "features=base\n", "other.txt": "base\n"}, "base")

    def merge_cli(self, action, *args, success=True):
        proc = subprocess.run([sys.executable, str(ATLAS), "forge-merge", action,
                               str(self.repo / ".git" / "forge-merge.json"), *args],
                              capture_output=True, text=True)
        if success:
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        return proc.stderr

    def merge_input(self, name, payload):
        path = self.repo / ".git" / name
        path.write_text(json.dumps(payload))
        return str(path)

    def test_cli_replays_plan_and_binds_only_one_native_dispatch(self):
        repo = self.repo
        left, right = parallel_changes(repo, {"config.txt": "features=left\n"},
                                       {"config.txt": "features=right\n"}, "true", "true")
        inputs = {"left": asdict(left), "right": asdict(right), "integration_check": "true", "run_id": "run_1"}
        source = self.merge_input("input.json", inputs)
        first = self.merge_cli("plan", "--repo", str(repo), "--input", source)
        self.assertTrue(Path(first["launch"]["order"]).is_file())
        self.assertEqual(first["launch"]["repo_selector"], f"path:{repo.resolve()}")
        resumed = self.merge_cli("plan", "--repo", str(repo), "--input", source)
        self.assertEqual(resumed, first)
        changed = self.merge_input("changed.json", {**inputs, "integration_check": "false"})
        self.assertIn("different inputs", self.merge_cli("plan", "--repo", str(repo), "--input", changed, success=False))

        native = ["--run", "run_1", "--task", "task_neutral", "--agent", "codex"]
        error = self.merge_cli("bind", *native, "--dispatch", left.dispatch, success=False)
        self.assertIn("fresh Codex", error)
        bound = self.merge_cli("bind", *native, "--dispatch", "dispatch_neutral")
        self.assertEqual(bound["worker"]["dispatch"], "dispatch_neutral")
        self.assertEqual(self.merge_cli("bind", *native, "--dispatch", "dispatch_neutral"), bound)
        self.assertIn("already bound", self.merge_cli("bind", *native, "--dispatch", "dispatch_other", success=False))

    def test_cli_blocks_integration_while_owner_gate_is_pending(self):
        repo = self.repo
        left, right = parallel_changes(
            repo, {"config.txt": "format=csv\n"}, {"config.txt": "format=json\n"},
            "grep -qx format=csv config.txt", "grep -qx format=json config.txt",
        )
        source = self.merge_input("input.json", {"left": asdict(left), "right": asdict(right),
                                                "integration_check": "test -s config.txt", "run_id": "run_1"})
        original = self.merge_cli("plan", "--repo", str(repo), "--input", source)
        self.merge_cli("bind", "--run", "run_1", "--task", "task_neutral",
                       "--dispatch", "dispatch_neutral", "--agent", "codex")
        question = self.merge_input("owner.json", {
            "question": "Which export format should be the default?",
            "alternatives": [{"option": "CSV", "impact": "Revise RIGHT's check."},
                             {"option": "JSON", "impact": "Revise LEFT's check."}],
        })
        gate_args = ("--report", question, "--dispatch", "dispatch_neutral", "--message", "msg_question")
        requested = self.merge_cli("gate", *gate_args)
        self.assertEqual(requested, self.merge_cli("gate", *gate_args))
        gate_argv = requested["gate"]["argv"]
        self.assertEqual(json.loads(gate_argv[gate_argv.index("--options") + 1]), ["CSV", "JSON"])

        git(repo, "switch", "-qc", "neutral", original["plan"]["parents"][0])
        git(repo, "merge", "--no-ff", "--no-commit", original["plan"]["parents"][1], check=False)
        commit(repo, {"config.txt": "format=csv\n"}, "use the approved CSV default")
        candidate = git(repo, "rev-parse", "HEAD").stdout.strip()
        verify = ("--repo", str(repo), "--dispatch", "dispatch_neutral", "--candidate", candidate)
        native_gate = {"id": "gate_exact", "task_id": "task_neutral", "status": "pending",
                       "question": requested["gate"]["argv"][4]}
        receipt = self.merge_input("gate-list.json", {"ok": True, "result": {"runId": "run_1", "gates": [native_gate]}})
        pending = self.merge_cli("decision", "--gates", receipt)
        self.assertEqual(pending["gate"]["id"], "gate_exact")
        self.assertIn("awaiting the owner", self.merge_cli("verify", *verify, success=False))

        native_gate.update(status="resolved", resolution="CSV")
        receipt = self.merge_input("gate-list.json", {"ok": True, "result": {"runId": "run_1", "gates": [native_gate]}})
        checks = self.merge_input("checks.json", {"RIGHT": left.check})
        approved = self.merge_cli("decision", "--gates", receipt, "--checks", checks)
        self.assertEqual(approved["decision"]["option"], "CSV")
        self.assertEqual(approved, self.merge_cli("decision", "--gates", receipt))
        wrong = (*verify[:-1], original["plan"]["parents"][0])
        self.assertIn("reported commit", self.merge_cli("verify", *wrong, success=False))
        verified = self.merge_cli("verify", *verify)
        self.assertEqual(verified["verification"]["candidate"], candidate)
        self.assertEqual(verified, self.merge_cli("verify", *verify))
        self.assertEqual(git(repo, "rev-parse", "integration").stdout.strip(), original["plan"]["parents"][0])

    def test_clean_merge_uses_ordinary_path(self):
        repo = self.repo
        left, right = parallel_changes(repo, {"config.txt": "features=left\n"},
                                       {"other.txt": "right\n"}, "true", "true")
        before = git(repo, "rev-parse", "HEAD").stdout
        plan = reconciliation.plan_merge(repo, left, right, "true")
        source = self.merge_input("input.json", {"left": asdict(left), "right": asdict(right),
                                                "integration_check": "true"})
        cli = self.merge_cli("plan", "--repo", str(repo), "--input", source)

        self.assertEqual(plan["route"], "ordinary")
        self.assertEqual(cli["plan"], plan)
        self.assertNotIn("launch", cli)
        self.assertNotIn("worker", plan)
        self.assertEqual(git(repo, "rev-parse", "HEAD").stdout, before)
        git(repo, "merge", "--no-ff", "--no-edit", plan["parents"][1])
        self.assertEqual((repo / "config.txt").read_text(), "features=left\n")
        self.assertEqual((repo / "other.txt").read_text(), "right\n")

    def test_compatible_conflict_requires_fresh_forge_and_checks_both_intents(self):
        repo = self.repo
        left, right = parallel_changes(
            repo, {"config.txt": "features=base,left\n"},
            {"config.txt": "features=base,right\n", "other.txt": "right-only change\n"},
            "grep -q left config.txt", "grep -q right config.txt",
        )
        plan = reconciliation.plan_merge(repo, left, right,
                                         "grep -qx features=base,left,right config.txt")
        self.assertEqual(plan["route"], "reconcile")
        self.assertEqual(plan["paths"], ["config.txt"])
        self.assertEqual(plan["worker"], {"role": "forge", "agent": "codex", "fresh": True,
                                          "excluded_dispatches": ["dispatch-left", "dispatch-right"]})
        self.assertEqual(git(repo, "status", "--porcelain").stdout, "")
        self.assertEqual(git(repo, "rev-parse", "HEAD").stdout.strip(), plan["parents"][0])
        order = reconciliation.render_order(plan)
        for side in (left, right):
            self.assertIn(f":{side.handoff}", order)
            self.assertIn(side.check, order)
        self.assertEqual(order.count("git diff "), 2)
        self.assertIn("grep -qx features=base,left,right config.txt", order)

        git(repo, "switch", "-qc", "neutral", plan["parents"][0])
        merge = git(repo, "merge", "--no-ff", "--no-commit", plan["parents"][1], check=False)
        self.assertEqual(merge.returncode, 1)
        commit(repo, {"config.txt": "features=base,left,right\n"}, "preserve both approved features")
        with self.assertRaisesRegex(ValueError, "fresh Codex"):
            reconciliation.verify_candidate(repo, plan, "dispatch-left")
        result = reconciliation.verify_candidate(repo, plan, "dispatch-neutral")
        self.assertEqual(result["checks"], [left.check, right.check, plan["integration_check"]])
        self.assertEqual(result["review"], {"role": "gauge", "agent": "antigravity"})
        self.assertEqual(git(repo, "rev-parse", "integration").stdout.strip(), plan["parents"][0])

        (repo / "config.txt").write_text("features=base,right,left\n")
        git(repo, "commit", "-qam", "wrong feature ordering", "--amend")
        with self.assertRaisesRegex(ValueError, "Command failed.*grep -qx features=base,left,right"):
            reconciliation.verify_candidate(repo, plan, "dispatch-neutral")

        git(repo, "reset", "--hard", plan["parents"][0])
        git(repo, "merge", "--no-ff", "--no-commit", plan["parents"][1], check=False)
        commit(repo, {"config.txt": "features=base,left,right\n", "other.txt": "unrelated edit\n"},
               "preserve both features with an unrelated edit")
        with self.assertRaisesRegex(ValueError, "outside conflict paths.*other.txt"):
            reconciliation.verify_candidate(repo, plan, "dispatch-neutral")

    def test_product_tradeoff_builds_one_owner_gate_without_mutation(self):
        repo = self.repo
        left, right = parallel_changes(
            repo, {"config.txt": "format=csv\n"}, {"config.txt": "format=json\n"},
            "grep -qx format=csv config.txt", "grep -qx format=json config.txt",
        )
        refs_before = git(repo, "show-ref").stdout
        plan = reconciliation.plan_merge(repo, left, right, "test -s config.txt")
        report = {"question": "Which single default export format should we ship?",
                  "alternatives": [{"option": "CSV", "impact": "Preserves LEFT, requires revising RIGHT's check."},
                                   {"option": "JSON", "impact": "Preserves RIGHT, requires revising LEFT's check."}]}
        gate = reconciliation.owner_gate(plan, "task_integration", report)
        self.assertEqual(gate["state"], "awaiting_owner")
        self.assertEqual(gate["argv"][:4], ["gate-create", "--task", "task_integration", "--question"])
        self.assertIn("LEFT and RIGHT", gate["argv"][4])
        self.assertIn("config.txt", gate["argv"][4])
        self.assertIn("Which single default export format should we ship?", gate["argv"][4])
        self.assertIn("requires revising RIGHT's check", gate["argv"][4])
        self.assertIn("requires revising LEFT's check", gate["argv"][4])
        self.assertEqual(gate["alternatives"], report["alternatives"])
        self.assertEqual(git(repo, "show-ref").stdout, refs_before)
        self.assertEqual(git(repo, "status", "--porcelain").stdout, "")

    def test_documented_mechanical_regeneration_uses_no_worker_and_checks_output(self):
        repo = self.repo
        regenerate = r"printf 'features=base,left,right\n' > config.txt"
        check = "grep -qx features=base,left,right config.txt"
        # This fixture's generated file is reproduced by the pinned project recipe.
        commit(repo, {"GENERATING.md": f"Regenerate deterministically with `{regenerate}`. Verify with `{check}`.\n"},
               "document procedure before either branch")
        left, right = parallel_changes(
            repo, {"config.txt": "features=base,left\n"}, {"config.txt": "features=base,right\n"},
            "grep -q left config.txt", "grep -q right config.txt",
        )
        recipe = reconciliation.MechanicalProcedure("GENERATING.md", ("config.txt",), regenerate, check)
        plan = reconciliation.plan_merge(repo, left, right, "test -s config.txt", mechanical=recipe)
        self.assertEqual(plan["route"], "mechanical")
        self.assertNotIn("worker", plan)
        source = self.merge_input("input.json", {"left": asdict(left), "right": asdict(right),
                                                "integration_check": "test -s config.txt", "mechanical": asdict(recipe)})
        self.assertNotIn("launch", self.merge_cli("plan", "--repo", str(repo), "--input", source))
        git(repo, "switch", "-qc", "generated", plan["parents"][0])
        merge = git(repo, "merge", "--no-ff", "--no-commit", plan["parents"][1], check=False)
        self.assertEqual(merge.returncode, 1)
        self.merge_cli("regenerate", "--repo", str(repo))
        self.assertEqual((repo / "config.txt").read_text(), "features=base,left,right\n")
        git(repo, "commit", "-qm", "regenerate config")
        candidate = git(repo, "rev-parse", "HEAD").stdout.strip()
        verified = self.merge_cli("verify", "--repo", str(repo), "--candidate", candidate)
        self.assertIn(check, verified["verification"]["checks"])

        wrong_paths = reconciliation.MechanicalProcedure("GENERATING.md", ("other.txt",), regenerate, check)
        self.assertEqual(reconciliation.plan_merge(repo, left, right, "test -s config.txt",
                                                    target="integration", mechanical=wrong_paths)["route"], "reconcile")
