import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT_ROOT / "bin"))
import atlas_fishbone as fishbone
import atlas_wave as wave


def make_project(root: Path, *, route: str = "Big", check: str = "pytest -q", ac_extra: bool = False, init_git: bool = False) -> Path:
    proj = root / "proj"
    proj.mkdir(parents=True)
    if init_git:
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", str(root), "config", "user.name", "Test"], check=True)
    ac_lines = "- [ ] AC-01: Core works\n"
    if ac_extra:
        ac_lines += "- [ ] AC-02: Extra requirement\n"
    (proj / "BRIEF.md").write_text(
        f"# Project Record\n\n- **Active Route:** `{route}`\n\n## 3. Definition of Done\n\n" + ac_lines,
        encoding="utf-8",
    )
    (proj / "FISHBONE.json").write_text(
        json.dumps({
            "outcome": "Deliver feature",
            "outcome_check": "pytest -q",
            "jobs": [
                {
                    "id": "FB-01",
                    "title": "Build feature",
                    "owner": "Forge",
                    "needs": {},
                    "ac": ["AC-01"],
                    "outputs": ["artifacts/out.md"],
                    "check": check,
                }
            ],
        }),
        encoding="utf-8",
    )
    (proj / "orders").mkdir()
    (proj / "orders" / "FB-01.md").write_text("# Order FB-01\n", encoding="utf-8")
    if init_git:
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "init"], check=True)
    return proj


class PlanGuardsTest(unittest.TestCase):
    def test_lint_rejects_hollow_checks_and_allows_real_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad in ("true", "echo ok", "test -f artifacts/out.md", "test -f a && echo done", ":"):
                proj = make_project(Path(tmp) / f"bad-{abs(hash(bad))}", check=bad)
                res = fishbone.lint_plan(proj)
                self.assertFalse(res["valid"], f"expected hollow check {bad!r} to fail")
                self.assertTrue(any("hollow" in err for err in res["errors"]), res["errors"])

            ok_proj = make_project(Path(tmp) / "ok", check="pytest -q")
            res = fishbone.lint_plan(ok_proj)
            self.assertTrue(res["valid"], res["errors"])

    def test_lint_rejects_unmapped_acceptance_criteria(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = make_project(Path(tmp), ac_extra=True)
            res = fishbone.lint_plan(proj)
            self.assertFalse(res["valid"])
            self.assertTrue(any("AC-02" in err for err in res["errors"]), res["errors"])

    def test_big_wave_requires_non_blocking_plan_md_unless_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = make_project(Path(tmp), route="Big", init_git=True)
            with self.assertRaisesRegex(ValueError, "qa/PLAN.md"):
                wave.run_wave(proj, KIT_ROOT, "orca", dry_run=True)

            # Escape hatch works
            res_skip = wave.run_wave(proj, KIT_ROOT, "orca", dry_run=True, skip_plan_check=True)
            self.assertTrue(res_skip["dry_run"])

            # Failing verdict still blocks
            (proj / "qa").mkdir()
            (proj / "qa" / "PLAN.md").write_text("Verdict: CHANGES_REQUIRED\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "blocking/failing verdict"):
                wave.run_wave(proj, KIT_ROOT, "orca", dry_run=True)

            # Clean qa/PLAN.md unblocks
            (proj / "qa" / "PLAN.md").write_text("# Plan Review\nNo blocking findings.\n", encoding="utf-8")
            res_ok = wave.run_wave(proj, KIT_ROOT, "orca", dry_run=True)
            self.assertTrue(res_ok["dry_run"])

    def test_focused_wave_does_not_require_plan_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = make_project(Path(tmp), route="Focused", init_git=True)
            res = wave.run_wave(proj, KIT_ROOT, "orca", dry_run=True)
            self.assertTrue(res["dry_run"])


if __name__ == "__main__":
    unittest.main()
