"""PR 1b: attempt classes and capacity, cancel, retry budget, and cleanup that never blocks delivery."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import Rig, board, forge

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import atlas_wave as wave  # noqa: E402


def entry(status, live, outcome=None):
    outcome = outcome or {"completed": "succeeded", "dispatched": "in_progress"}.get(status, "failed")
    return {"state": "dispatched", "dispatch": "ctx_1", "dispatch_status": status, "outcome": outcome,
            "liveness": "live" if live else "exited"}


class ClassifyTests(unittest.TestCase):
    def test_classes(self):
        self.assertEqual(wave.classify(entry("dispatched", True)), "active")
        self.assertEqual(wave.classify(entry("completed", True)), "done_retained")
        self.assertEqual(wave.classify(entry("failed", True)), "failed_live")
        self.assertEqual(wave.classify(entry("failed", False)), "exited")
        self.assertEqual(wave.classify({"state": "not_started"}), "not_started")
        self.assertEqual(wave.classify({"state": "dispatched", "dispatch": "ctx_1"}), "unresolved")
        self.assertEqual(wave.classify(dict(entry("dispatched", True), liveness="unknown")), "unresolved")


class LifecycleTests(unittest.TestCase):
    def tearDown(self):
        self.rig.close()

    def wave(self, *extra):
        result, data = self.rig.json("wave", self.rig.project, "--json", *extra)
        return data

    def started(self):
        return [c for c in self.rig.calls("worker-start")]

    def test_failed_live_frees_slot_and_is_never_retried(self):
        self.rig = Rig(board(*(forge(f"FB-0{n}") for n in range(1, 6))))
        self.assertEqual(len(self.wave()["results"]), 4)  # MAX_WAVE
        failed = self.rig.ledger()["FB-01"]["dispatch"]
        self.rig.set_dispatch(failed, "failed", live=True)
        data = self.wave("--retry")
        self.assertEqual([r["job"] for r in data["results"]], ["FB-05"])
        self.assertEqual(len(self.started()), 5)
        self.assertEqual(self.rig.ledger()["FB-01"]["dispatch"], failed)  # not retried while its terminal lives
        resume, out = self.rig.json("resume", self.rig.project, "--json")
        self.assertEqual(out["classes"]["FB-01"], "failed_live")

    def test_check_failure_budget_then_diagnose(self):
        self.rig = Rig(board(forge("FB-01")))
        self.wave()
        self.rig.set_dispatch("ctx_1", "failed", live=False)
        self.wave("--retry")
        self.assertEqual(len(self.started()), 2)
        self.assertEqual(self.rig.ledger()["FB-01"]["check_failures"], 1)
        self.rig.set_dispatch(self.rig.ledger()["FB-01"]["dispatch"], "failed", live=False)
        data = self.wave("--retry")
        self.assertEqual(len(self.started()), 2)
        self.assertTrue(any("atlas diagnose" in why for _job, why in data["blockers"]), data["blockers"])
        # A re-cut order is a new attempt series: the budget resets.
        (self.rig.project / "orders" / "FB-01.md").write_text("order FB-01, narrowed after diagnosis",
                                                              encoding="utf-8")
        self.rig.commit("re-cut FB-01")
        self.wave("--retry")
        self.assertEqual(len(self.started()), 3)
        self.assertEqual(self.rig.ledger()["FB-01"]["check_failures"], 0)

    def test_launch_retry_budget(self):
        self.rig = Rig(board(forge("FB-01")))
        self.rig.update(lambda s: s.update(reject_next_start=True))
        self.wave()
        self.rig.update(lambda s: s.update(reject_next_start=True))
        self.wave("--retry")
        self.assertEqual(self.rig.ledger()["FB-01"]["launch_retries"], 1)
        data = self.wave("--retry")
        self.assertTrue(any("launch already retried" in why for _job, why in data["blockers"]), data["blockers"])
        self.assertEqual(len(self.started()), 2)

    def test_cancel_persists_first_and_stops_only_exact_live(self):
        self.rig = Rig(board(forge("FB-01"), forge("FB-02"), forge("FB-03")))
        self.wave()
        self.rig.set_dispatch("ctx_2", "completed", live=False)
        ledger = self.rig.ledger()
        ledger["FB-09"] = dict(ledger["FB-01"], run_id="run_other")  # a foreign run's attempt
        (self.rig.project / ".atlas" / "wave.json").write_text(json.dumps(ledger), encoding="utf-8")
        result, data = self.rig.json("cancel", self.rig.project, "--reason", "owner said stop", "--json")
        self.assertIn(("FB-09", "foreign run or host"), [tuple(row) for row in data["skipped"]])
        self.assertEqual(self.rig.state()["stop_saw_cancel"], [True, True])  # persisted before any stop
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.rig.run_state()["cancel"]["reason"], "owner said stop")
        self.assertEqual(sorted(r["dispatch"] for r in data["stopped"]), ["ctx_1", "ctx_3"])
        stops = self.rig.calls("worker-stop")
        self.assertEqual(len(stops), 2)
        self.assertTrue(all("--retry-request" in call for call in stops))
        before = len(self.rig.calls())
        for verb in ("wave", "review", "resume"):
            out = self.rig.atlas(verb, self.rig.project)
            self.assertIn("cancel", (out.stdout + out.stderr).lower(), verb)
        self.assertEqual(self.wave_exit(), 2)
        self.assertEqual(len(self.rig.calls()), before)  # no Orca call after cancel
        # Cancel again is idempotent: same stop request IDs, no second stop of exited workers.
        self.rig.atlas("cancel", self.rig.project)
        self.assertEqual(len(self.rig.calls("worker-stop")), 2)

    def wave_exit(self):
        return self.rig.atlas("wave", self.rig.project).returncode

    def test_delivery_not_blocked_by_live_terminal(self):
        self.rig = Rig(board(forge("FB-01"), forge("FB-02")))
        self.wave()
        self.rig.work("FB-01", live=True)
        self.rig.work("FB-02")  # done but the terminal stays open
        resume, out = self.rig.json("resume", self.rig.project, "--json")
        self.assertEqual(self.rig.ledger()["FB-01"]["integration"]["state"], "closed")
        self.assertEqual(out["classes"]["FB-01"], "done_retained")
        self.assertEqual(self.rig.calls("worktree"), [])  # cleanup refused: still live
        self.rig.finish_outcome()
        result, data = self.rig.json("deliver", self.rig.project, "--no-review", "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("FB-01", data["cleanup_deferred"])


    def test_cleanup_conditions(self):
        self.rig = rig = Rig(board(forge("FB-01"), forge("FB-02")))
        self.wave()
        rig.work("FB-01")
        rig.work("FB-02", live=True)
        rig.json("resume", rig.project, "--json")

        def cleanup(job):
            result = rig.atlas("cleanup", rig.project, "--job", job, "--json")
            return json.loads(result.stdout)

        # Live terminal: the worker has not exited.
        self.assertTrue(cleanup("FB-02")["blockers"])
        entry = rig.ledger()["FB-01"]
        tree = Path(entry["worktree_path"])
        # Dirty worktree.
        (tree / "scratch.txt").write_text("x", encoding="utf-8")
        self.assertIn("cleanliness", cleanup("FB-01")["blockers"][0][1])
        (tree / "scratch.txt").unlink()
        # Moved tip.
        (tree / "later.txt").write_text("x", encoding="utf-8")
        moved = rig.commit("later", tree)
        self.assertTrue(cleanup("FB-01")["blockers"])
        subprocess.run(["git", "-C", str(tree), "reset", "-q", "--hard", f"{moved}^"], check=True)
        # A live terminal still attached to the worktree.
        rig.update(lambda s: s.setdefault("terminals", {}).__setitem__(entry["worktree_id"], [{"id": "t1"}]))
        self.assertIn("live terminals", cleanup("FB-01")["blockers"][0][1])
        rig.update(lambda s: s["terminals"].pop(entry["worktree_id"]))
        # Every condition holds: removed.
        self.assertEqual([row["job"] for row in cleanup("FB-01")["removed"]], ["FB-01"])
        self.assertFalse(tree.exists())


if __name__ == "__main__":
    unittest.main()
