"""v6 end-to-end offline loop: plan -> atlas wave (fake orca) -> worker handoff from template -> fishbone close -> next wave."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
ATLAS = [sys.executable, str(KIT_ROOT / "bin" / "atlas")]

BOARD = {
    "outcome": "Greeting page shows the user's name.",
    "outcome_check": "Open the page and read the greeting.",
    "jobs": [
        {"id": "FB-01", "title": "Build the greeting logic", "owner": "Forge", "needs": {}, "ac": ["AC-01"],
         "outputs": ["artifacts/FB-01.md"], "check": "pytest -q"},
        {"id": "FB-02", "title": "Build the greeting page", "owner": "Forge", "needs": {}, "ac": ["AC-01"],
         "outputs": ["artifacts/FB-02.md"], "check": "npm test"},
        {"id": "FB-03", "title": "Write the release note", "owner": "Quill", "needs": {}, "ac": ["AC-02"],
         "outputs": ["artifacts/notes.md"], "check": "Read it against AC-02"},
        {"id": "FB-04", "title": "Assemble the deliverable", "owner": "Forge",
         "needs": {"FB-01": "logic", "FB-02": "page", "FB-03": "note"}, "ac": ["AC-01", "AC-02"],
         "outputs": ["artifacts/FB-04.md"], "check": "pytest -q"},
    ],
}

FAKE_ORCA = """#!/usr/bin/env python3
import json, os, sys
with open(os.environ["FAKE_ORCA_LOG"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
title = sys.argv[sys.argv.index("--task-title") + 1]
print(json.dumps({"ok": True, "result": {"worker": {"dispatch": {"id": "ctx_" + title.lower()}}}}))
"""


def fill_handoff(job, outputs):
    text = (KIT_ROOT / "templates" / "HANDOFF.md").read_text(encoding="utf-8")
    text = text.replace("`<FB-ID>`", f"`{job}`", 1).replace("`COMPLETE` | `BLOCKED`", "`COMPLETE`")
    text = text.replace("- `<artifacts/file>` — <one line>", "\n".join(f"- `{o}` — done" for o in outputs))
    text = text.replace("<PASS + the decisive line of output>", "PASS — 3 passed")
    return text


class TestV6Wave(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        self.repo = root.resolve()
        self.project = root / "projects" / "2026-12-03-greet"
        (self.project / "orders").mkdir(parents=True)
        (self.project / "BRIEF.md").write_text("# Brief\n\n## 3. Definition of Done\n- [ ] `AC-01:` greet\n- [ ] `AC-02:` note\n", encoding="utf-8")
        (self.project / "FISHBONE.json").write_text(json.dumps(BOARD), encoding="utf-8")
        for job in BOARD["jobs"]:
            (self.project / "orders" / f"{job['id']}.md").write_text("order", encoding="utf-8")
        fake = root / "orca"
        fake.write_text(FAKE_ORCA, encoding="utf-8")
        fake.chmod(0o755)
        self.log = root / "orca.log"
        self.env = {**os.environ, "ORCA_CLI_COMMAND": str(fake), "FAKE_ORCA_LOG": str(self.log)}

    def tearDown(self):
        self.tmp.cleanup()

    def atlas(self, *args):
        return subprocess.run(ATLAS + list(args), capture_output=True, text=True, env=self.env)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def commit_plan(self):
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "plan"], check=True)

    def test_uncommitted_plan_blocks_parallel_worktrees(self):
        r = self.atlas("wave", str(self.project))
        self.assertEqual(r.returncode, 2)
        self.assertIn("Commit the project folder first", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_full_loop_parallel_then_dependent_wave(self):
        self.assertEqual(self.atlas("fishbone", "lint", str(self.project)).returncode, 0)
        self.commit_plan()

        r = self.atlas("wave", str(self.project), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        res = json.loads(r.stdout)
        started = {s["job"]: s for s in res["results"]}
        self.assertEqual(set(started), {"FB-01", "FB-02", "FB-03"})  # FB-04 waits on its needs
        # Parallel Forge jobs use separate worktrees. Quill starts in the target repo.
        self.assertEqual(started["FB-01"]["worktree"][:4], ["--worktree", "new-top-level", "--repo", f"path:{self.repo}"])
        self.assertEqual(started["FB-01"]["agent"], "codex")
        self.assertEqual(started["FB-03"]["worktree"], ["--worktree", f"path:{self.repo}"])
        self.assertEqual(started["FB-03"]["agent"], "antigravity")
        self.assertEqual(started["FB-03"]["model"], "gemini-4-carbon-medium")
        self.assertEqual(started["FB-01"]["dispatch"], "ctx_fb-01")
        self.assertEqual(len(self.calls()), 3)
        quill = next(call for call in self.calls() if call[call.index("--task-title") + 1] == "FB-03")
        self.assertEqual(quill[quill.index("--model") + 1], "gemini-4-carbon-medium")
        self.assertNotIn("--effort", quill)

        # Re-running the wave starts nothing new (idempotent; no double spend).
        r = self.atlas("wave", str(self.project), "--json")
        self.assertEqual(json.loads(r.stdout)["results"], [])
        self.assertEqual(len(self.calls()), 3)

        # Workers finish: handoff from the template + evidence, then mechanical close.
        for job, outs in (("FB-01", ["artifacts/FB-01.md"]), ("FB-02", ["artifacts/FB-02.md"]), ("FB-03", ["artifacts/notes.md"])):
            for o in outs:
                (self.project / o).parent.mkdir(parents=True, exist_ok=True)
                (self.project / o).write_text("branch fb, commit abc", encoding="utf-8")
            (self.project / "handoffs").mkdir(exist_ok=True)
            (self.project / "handoffs" / f"HANDOFF-{job}.md").write_text(fill_handoff(job, outs), encoding="utf-8")
            ev = self.project / "verification" / "evidence" / f"{job}.md"
            ev.parent.mkdir(parents=True, exist_ok=True)
            ev.write_text("Check: pytest -q\nObserved: 3 passed\nResult: PASS\n", encoding="utf-8")
            c = self.atlas("fishbone", "close", str(self.project), job)
            self.assertEqual(c.returncode, 0, c.stdout + c.stderr)

        # Dependent job is now READY and starts alone, in place.
        r = self.atlas("wave", str(self.project), "--json")
        res = json.loads(r.stdout)
        self.assertEqual([s["job"] for s in res["results"]], ["FB-04"])
        self.assertEqual(res["results"][0]["worktree"], ["--worktree", f"path:{self.repo}"])

    def test_project_outside_git_repo_fails_clearly(self):
        with tempfile.TemporaryDirectory() as bare:
            proj = Path(bare) / "p"
            proj.mkdir()
            for name in ("BRIEF.md", "FISHBONE.json"):
                (proj / name).write_text((self.project / name).read_text(), encoding="utf-8")
            r = self.atlas("wave", str(proj))
            self.assertEqual(r.returncode, 2)
            self.assertIn("git init", r.stderr)

    def test_missing_order_is_reported_not_started(self):
        (self.project / "orders" / "FB-02.md").unlink()
        self.commit_plan()
        res = json.loads(self.atlas("wave", str(self.project), "--json").stdout)
        self.assertIn("FB-02", dict(res["skipped"]))
        self.assertNotIn("FB-02", {s["job"] for s in res["results"]})

    def test_wave_resolves_models_from_roles_and_forge_override(self):
        board = json.loads((self.project / "FISHBONE.json").read_text())
        board["jobs"][0]["agent"] = "antigravity"
        board["jobs"][1]["owner"] = "Scout"
        board["jobs"][2]["owner"] = "Gauge"
        (self.project / "FISHBONE.json").write_text(json.dumps(board))

        result = self.atlas("wave", str(self.project), "--dry-run", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        commands = json.loads(result.stdout)["commands"]
        self.assertEqual(
            {cmd[cmd.index("--task-title") + 1]: (
                cmd[cmd.index("--agent") + 1], cmd[cmd.index("--model") + 1]
            ) for cmd in commands},
            {
                "FB-01": ("antigravity", "gemini-4-carbon-medium"),
                "FB-02": ("antigravity", "gemini-4-hydrogen-medium"),
                "FB-03": ("antigravity", "gemini-4-neon-high"),
            },
        )
        self.assertEqual(self.calls(), [])

    def test_atlas_worker_defaults_to_codex(self):
        result = self.atlas("run", "Coordinate this job", "--workspace", str(self.repo),
                            "--worktree", f"path:{self.repo}", "--mode", "worker")
        self.assertEqual(result.returncode, 0, result.stderr)
        worker, = self.calls()
        self.assertEqual(worker[worker.index("--agent") + 1], "codex")

    def test_wave_gauge_review_of_gemini_override_uses_codex(self):
        board_path = self.project / "FISHBONE.json"
        board = json.loads(board_path.read_text())
        forge = board["jobs"][0]
        forge["agent"] = "antigravity"
        board["jobs"][2].update(owner="Gauge", needs={forge["id"]: "Review this delta."})
        board_path.write_text(json.dumps(board))
        started = self.atlas("wave", str(self.project), "--job", forge["id"])
        self.assertEqual(started.returncode, 0, started.stderr)

        (self.project / "artifacts").mkdir()
        (self.project / forge["outputs"][0]).write_text("Gemini-authored change")
        (self.project / "handoffs").mkdir()
        (self.project / "handoffs" / "HANDOFF-FB-01.md").write_text(fill_handoff("FB-01", forge["outputs"]))
        evidence = self.project / "verification" / "evidence" / "FB-01.md"
        evidence.parent.mkdir(parents=True)
        evidence.write_text("Check: pytest -q\nObserved: 3 passed\nResult: PASS\n")
        closed = self.atlas("fishbone", "close", str(self.project), forge["id"])
        self.assertEqual(closed.returncode, 0, closed.stderr)

        review = self.atlas("wave", str(self.project), "--job", "FB-03", "--json")
        self.assertEqual(review.returncode, 0, review.stderr)
        builder, reviewer = self.calls()
        self.assertEqual(builder[builder.index("--model") + 1], "gemini-4-carbon-medium")
        self.assertEqual(reviewer[reviewer.index("--agent") + 1], "codex")
        self.assertNotIn("--model", reviewer)


if __name__ == "__main__":
    unittest.main()
