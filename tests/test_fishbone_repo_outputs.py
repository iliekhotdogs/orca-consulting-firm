import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
ATLAS_BIN = KIT_ROOT / "bin" / "atlas"


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
    ).strip()


class FishboneRepoOutputsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.name", "Test")
        _git(self.repo, "config", "user.email", "test@example.com")
        self.project = self.repo / "projects" / "demo"
        self.project.mkdir(parents=True)
        (self.project / "BRIEF.md").write_text(
            "# Project Record (`BRIEF.md`)\n"
            "- **Execution Plan:** `FISHBONE.json`\n\n"
            "## 3. Definition of Done (Acceptance Criteria)\n"
            "- [ ] `AC-01:` Implement math module.\n"
            "- [ ] `AC-02:` Review candidate.\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def atlas(self, *args: str):
        return subprocess.run(
            [sys.executable, str(ATLAS_BIN), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def _write_board(self, jobs):
        board = {
            "outcome": "Verified math module and QA review.",
            "outcome_check": "node --test",
            "jobs": jobs,
        }
        (self.project / "FISHBONE.json").write_text(json.dumps(board, indent=2), encoding="utf-8")

    def _write_evidence_and_handoff(self, ident: str, outputs: list, ac: str):
        (self.project / "handoffs").mkdir(exist_ok=True)
        (self.project / "verification" / "evidence").mkdir(parents=True, exist_ok=True)
        out_lines = "\n".join(f"- `{o}` — delivered" for o in outputs)
        (self.project / "handoffs" / f"HANDOFF-{ident}.md").write_text(
            f"# Handoff\n"
            f"- **Workstream / Task ID:** `{ident}`\n"
            f"- **From:** `Forge (codex)`\n"
            f"- **Applicable AC IDs:** `{ac}`\n"
            f"- **Status:** `COMPLETE`\n\n"
            f"## 1. Output Files Produced\n{out_lines}\n\n"
            f"## 3. Verification Performed\n- **Check:** `node --test`\n- **Result:** PASS\n",
            encoding="utf-8",
        )
        (self.project / "verification" / "evidence" / f"{ident}.md").write_text(
            "Check: node --test\nObserved: 2/2 passed\nResult: PASS\n",
            encoding="utf-8",
        )

    def test_repo_relative_and_qa_outputs_close_and_fingerprint(self):
        self._write_board([
            {
                "id": "FB-01",
                "title": "Implement math helper",
                "owner": "Forge",
                "needs": {},
                "ac": ["AC-01"],
                "outputs": ["repo:src/math.js"],
                "check": "node --test",
            },
            {
                "id": "FB-02",
                "title": "Review math helper",
                "owner": "Gauge",
                "needs": {"FB-01": "Review math.js."},
                "ac": ["AC-02"],
                "outputs": ["qa/REVIEW-round-1.md"],
                "check": "Verify verdict",
            },
        ])
        lint = self.atlas("fishbone", "lint", str(self.project))
        self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)

        (self.repo / "src").mkdir()
        (self.repo / "src" / "math.js").write_text("export const add = (a, b) => a + b;\n", encoding="utf-8")
        self._write_evidence_and_handoff("FB-01", ["repo:src/math.js"], "AC-01")
        close1 = self.atlas("fishbone", "close", str(self.project), "FB-01")
        self.assertEqual(close1.returncode, 0, close1.stdout + close1.stderr)

        (self.project / "qa").mkdir()
        (self.project / "qa" / "REVIEW-round-1.md").write_text("- **Verdict:** APPROVED\n", encoding="utf-8")
        self._write_evidence_and_handoff("FB-02", ["qa/REVIEW-round-1.md"], "AC-02")
        close2 = self.atlas("fishbone", "close", str(self.project), "FB-02")
        self.assertEqual(close2.returncode, 0, close2.stdout + close2.stderr)

        shown = json.loads(self.atlas("fishbone", "show", str(self.project), "--json").stdout)
        self.assertTrue(shown["complete"])

        # Editing the repo-relative source file invalidates FB-01's fingerprint -> STALE
        (self.repo / "src" / "math.js").write_text("export const add = (a, b) => a - b;\n", encoding="utf-8")
        shown2 = json.loads(self.atlas("fishbone", "show", str(self.project), "--json").stdout)
        statuses = {j["id"]: j["status"] for j in shown2["jobs"]}
        self.assertEqual(statuses["FB-01"], "STALE")
        self.assertEqual(statuses["FB-02"], "BLOCKED")

    def test_overlapping_repo_and_project_paths_rejected(self):
        self._write_board([
            {
                "id": "FB-01",
                "title": "Write report directly",
                "owner": "Quill",
                "needs": {},
                "ac": ["AC-01"],
                "outputs": ["artifacts/report.md"],
                "check": "Check report",
            },
            {
                "id": "FB-02",
                "title": "Write same report via repo prefix",
                "owner": "Forge",
                "needs": {},
                "ac": ["AC-02"],
                "outputs": ["repo:projects/demo/artifacts/report.md"],
                "check": "Check report",
            },
        ])
        lint = self.atlas("fishbone", "lint", str(self.project))
        self.assertNotEqual(lint.returncode, 0)
        self.assertIn("Overlapping output ownership", lint.stdout + lint.stderr)

    def test_reserved_and_escaping_repo_paths_rejected(self):
        for bad in ("repo:.git/config", "repo:.atlas/wave.json", "repo:../outside.txt"):
            self._write_board([
                {
                    "id": "FB-01",
                    "title": "Bad output path",
                    "owner": "Forge",
                    "needs": {},
                    "ac": ["AC-01", "AC-02"],
                    "outputs": [bad],
                    "check": "Check",
                },
            ])
            lint = self.atlas("fishbone", "lint", str(self.project))
            self.assertNotEqual(lint.returncode, 0, f"Expected failure for {bad}")

    def test_repo_output_outside_git_repo_rejected(self):
        with tempfile.TemporaryDirectory() as plain_dir:
            proj = Path(plain_dir) / "p"
            proj.mkdir()
            (proj / "BRIEF.md").write_text(
                "## 3. Definition of Done (Acceptance Criteria)\n- [ ] `AC-01:` Build.\n",
                encoding="utf-8",
            )
            (proj / "FISHBONE.json").write_text(
                json.dumps({
                    "outcome": "Done.",
                    "outcome_check": "Check.",
                    "jobs": [{
                        "id": "FB-01",
                        "title": "Build module",
                        "owner": "Forge",
                        "needs": {},
                        "ac": ["AC-01"],
                        "outputs": ["repo:src/app.py"],
                        "check": "pytest",
                    }],
                }),
                encoding="utf-8",
            )
            lint = self.atlas("fishbone", "lint", str(proj))
            self.assertNotEqual(lint.returncode, 0)
            self.assertIn("requires a git repository", lint.stdout + lint.stderr)


if __name__ == "__main__":
    unittest.main()
