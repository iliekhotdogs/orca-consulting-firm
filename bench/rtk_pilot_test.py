import json
from pathlib import Path
import subprocess
import sys
import unittest


PILOT = Path(__file__).with_name("rtk_pilot.py")


class PilotCLI(unittest.TestCase):
    def run_pilot(self, *args):
        return subprocess.run(
            [sys.executable, str(PILOT), *args], capture_output=True, text=True,
        )

    def test_missing_binary_reports_direct_fallback(self):
        result = self.run_pilot("--rtk", "/dev/null/no-rtk")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("use --direct", result.stderr)

    def test_direct_mode_runs_all_cases_without_an_adoption_decision(self):
        result = self.run_pilot("--direct")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["pilot_result"], "NOT RUN (direct only)")
        self.assertIsNone(report["adoption_decision"])
        self.assertEqual(
            {name: case["direct"]["exit_code"] for name, case in report["cases"].items()},
            {"passing_suite": 0, "intentional_failure": 1, "verbose_build": 0},
        )
        self.assertGreater(report["terminal_bytes"]["direct"], 0)
        self.assertTrue(report["cases"]["verbose_build"]["direct"]["artifact_verified"])


if __name__ == "__main__":
    unittest.main()
