"""PR 0: open_contracts schema and the deterministic plan-review trigger (R-04)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT_ROOT / "bin"))
import atlas_fishbone as fishbone  # noqa: E402

ATLAS = [sys.executable, str(KIT_ROOT / "bin" / "atlas")]

JOBS = [
    {"id": "FB-01", "title": "Parse the file", "owner": "Forge", "needs": {}, "ac": ["AC-01"],
     "outputs": ["artifacts/parser.md"], "check": "pytest -q"},
    {"id": "FB-02", "title": "Preview the rows", "owner": "Forge", "needs": {}, "ac": ["AC-01"],
     "outputs": ["artifacts/preview.md"], "check": "npm test"},
]


def brief(route="Big", override=None):
    lines = ["# Project Record (`BRIEF.md`)", "", f"- **Active Route:** `{route}`", "",
             "## 2. Decisions & Assumptions"]
    if override is not None:
        lines.append(f"- **Plan review:** {override}")
    lines += ["", "## 3. Definition of Done (Acceptance Criteria)", "- [ ] `AC-01:` import works", ""]
    return "\n".join(lines)


class PlanReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, contracts=None, route="Big", override=None, omit=False):
        board = {"outcome": "Import works.", "outcome_check": "Upload the sample.", "jobs": JOBS}
        if not omit:
            board["open_contracts"] = [] if contracts is None else contracts
        (self.project / "FISHBONE.json").write_text(json.dumps(board), encoding="utf-8")
        (self.project / "BRIEF.md").write_text(brief(route, override), encoding="utf-8")

    def test_open_contracts_schema(self):
        template = json.loads((KIT_ROOT / "templates" / "FISHBONE.json").read_text(encoding="utf-8"))
        self.assertEqual(template["open_contracts"], [])

        self.write([{"contract": "CSV columns between parser and preview", "jobs": ["FB-01", "FB-02"]}])
        fishbone.load_plan(self.project)

        cases = {
            "must be a list": "nope",
            "must be an object": ["x"],
            "contract": [{"contract": " ", "jobs": ["FB-01"]}],
            "one or more job IDs": [{"contract": "c", "jobs": []}],
            "unknown jobs: FB-09": [{"contract": "c", "jobs": ["FB-09"]}],
        }
        for message, contracts in cases.items():
            with self.subTest(message=message):
                self.write(contracts)
                with self.assertRaisesRegex(ValueError, message):
                    fishbone.load_plan(self.project)

        self.write(omit=True)
        fishbone.load_plan(self.project)

    def test_brief_plan_review_override(self):
        self.write(route="Focused", override="required")
        self.assertIn("brief:required", fishbone.plan_review_required(self.project)["reasons"])
        self.write(route="Focused", override="optional")
        self.assertEqual(fishbone.plan_review_required(self.project), {"required": False, "reasons": []})

    def test_plan_review_required_matrix(self):
        contract = [{"contract": "shared row type", "jobs": ["FB-01"]}]
        cases = [
            (dict(route="Big"), True, ["route:Big"]),
            (dict(route="Focused"), False, []),
            (dict(route="Focused", contracts=contract), True, ["open_contracts:1"]),
            (dict(route="Focused", override="required"), True, ["brief:required"]),
            (dict(route="Focused", contracts=contract, override="required"), True,
             ["open_contracts:1", "brief:required"]),
        ]
        for kwargs, required, reasons in cases:
            with self.subTest(**{k: str(v) for k, v in kwargs.items()}):
                self.write(**kwargs)
                self.assertEqual(fishbone.plan_review_required(self.project),
                                 {"required": required, "reasons": reasons})

        self.write(route="Focused", contracts=contract)
        out = subprocess.run(ATLAS + ["fishbone", "lint", str(self.project), "--json"],
                             capture_output=True, text=True)
        self.assertEqual(json.loads(out.stdout)["plan_review"]["reasons"], ["open_contracts:1"])


if __name__ == "__main__":
    unittest.main()
