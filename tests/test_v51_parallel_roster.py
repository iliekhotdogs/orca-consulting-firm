"""Tests for v5.1 lean 8-role roster, flat dispatch, parallel same-bot safety, curated brief, and tier overrides."""

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
ATLAS_BIN = str(KIT_ROOT / "bin" / "atlas")


def run_atlas(args, *, env=None):
    merged_env = os.environ.copy() if env is None else dict(env)
    return subprocess.run(
        [sys.executable, ATLAS_BIN] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=merged_env,
    )


class TestV51ParallelAndLeanRoster(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_parallel_same_bot_dispatches_do_not_clobber_gen_or_receipt_files(self):
        ws = self.root / "ws-parallel"
        ws.mkdir()
        wo1 = ws / "wo1.md"
        wo2 = ws / "wo2.md"
        wo1.write_text("Research competitors alpha.\n", encoding="utf-8")
        wo2.write_text("Research pricing beta.\n", encoding="utf-8")

        r1 = run_atlas([
            "dispatch", "scout", "--workspace", str(ws),
            "--job", "FB-01", "--work-order", str(wo1), "--dry-run", "--json",
        ])
        r2 = run_atlas([
            "dispatch", "scout", "--workspace", str(ws),
            "--job", "FB-02", "--work-order", str(wo2), "--dry-run", "--json",
        ])
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        d1 = json.loads(r1.stdout)
        d2 = json.loads(r2.stdout)

        self.assertEqual(d1["launch_key"], "scout-FB-01")
        self.assertEqual(d2["launch_key"], "scout-FB-02")
        self.assertNotEqual(d1["generated_files"]["prompt"], d2["generated_files"]["prompt"])
        self.assertIn("competitors alpha", Path(d1["generated_files"]["prompt"]).read_text(encoding="utf-8"))
        self.assertIn("pricing beta", Path(d2["generated_files"]["prompt"]).read_text(encoding="utf-8"))
        self.assertTrue((ws / ".atlas" / "receipts" / "scout-FB-01.json").is_file())
        self.assertTrue((ws / ".atlas" / "receipts" / "scout-FB-02.json").is_file())

    def test_adhoc_dispatches_without_job_get_unique_keys(self):
        ws = self.root / "ws-adhoc"
        ws.mkdir()
        r1 = run_atlas(["dispatch", "grunt", "--workspace", str(ws), "--dry-run", "--json"])
        r2 = run_atlas(["dispatch", "grunt", "--workspace", str(ws), "--dry-run", "--json"])
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        d1 = json.loads(r1.stdout)
        d2 = json.loads(r2.stdout)
        self.assertNotEqual(d1["launch_key"], d2["launch_key"])
        self.assertNotEqual(d1["generated_files"]["prompt"], d2["generated_files"]["prompt"])

    def test_curated_brief_injected_for_workers_but_stripped_for_fresh_context_reviewers(self):
        ws = self.root / "ws-brief"
        ws.mkdir()
        brief = ws / "BRIEF.md"
        brief.write_text("# Shared Brief\nDecision: use PostgreSQL.\n", encoding="utf-8")

        r_worker = run_atlas([
            "dispatch", "scout", "--workspace", str(ws),
            "--job", "FB-S1", "--brief", str(brief), "--dry-run", "--json",
        ])
        self.assertEqual(r_worker.returncode, 0, r_worker.stderr)
        dw = json.loads(r_worker.stdout)
        self.assertTrue(dw["context_budget"]["brief_injected"])
        self.assertFalse(dw["context_budget"]["fresh_context_enforced"])
        self.assertIn("Decision: use PostgreSQL.", Path(dw["generated_files"]["prompt"]).read_text(encoding="utf-8"))

        for reviewer in ("gauge", "vex"):
            r_rev = run_atlas([
                "dispatch", reviewer, "--workspace", str(ws),
                "--job", f"FB-{reviewer}", "--brief", str(brief), "--dry-run", "--json",
            ])
            self.assertEqual(r_rev.returncode, 0, r_rev.stderr)
            dr = json.loads(r_rev.stdout)
            self.assertFalse(dr["context_budget"]["brief_injected"])
            self.assertTrue(dr["context_budget"]["fresh_context_enforced"])
            self.assertNotIn("Decision: use PostgreSQL.", Path(dr["generated_files"]["prompt"]).read_text(encoding="utf-8"))

    def test_per_dispatch_tier_override_and_invalid_tier_rejection(self):
        ws = self.root / "ws-tier"
        ws.mkdir()
        r_ok = run_atlas([
            "dispatch", "forge", "--workspace", str(ws),
            "--job", "FB-DEEP", "--tier", "deep", "--dry-run", "--json",
        ])
        self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
        d_ok = json.loads(r_ok.stdout)
        self.assertEqual(d_ok["model_tier"], "deep")
        self.assertEqual(d_ok["model"], "opus")

        r_bad = run_atlas([
            "dispatch", "forge", "--workspace", str(ws),
            "--job", "FB-BAD", "--tier", "nonexistent-tier", "--dry-run",
        ])
        self.assertEqual(r_bad.returncode, 2)
        self.assertIn("not mapped", r_bad.stderr)

    def test_worktree_conflict_warning_strict_block_and_release_clear(self):
        ws = self.root / "ws-wt"
        ws.mkdir()
        fake_bin = self.root / "fake_orca"
        fake_bin.mkdir()
        orca_script = fake_bin / "orca"
        orca_script.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "args = sys.argv[1:]\n"
            "if args[:2] == ['repo', 'list']:\n"
            "    print(json.dumps({'result': {'repos': []}}))\n"
            "elif args[:2] == ['terminal', 'create']:\n"
            "    print(json.dumps({'result': {'handle': 'term_w1'}}))\n"
            "elif args[:2] == ['terminal', 'wait']:\n"
            "    print(json.dumps({'result': {'blockedReason': ''}}))\n"
            "elif args[:2] == ['terminal', 'close']:\n"
            "    print(json.dumps({'ok': True}))\n"
            "elif args[:2] == ['orchestration', 'worker-start']:\n"
            "    print(json.dumps({'result': {'dispatchId': 'disp_1'}}))\n",
            encoding="utf-8",
        )
        orca_script.chmod(orca_script.stat().st_mode | stat.S_IEXEC)
        env = os.environ.copy()
        env.update({"PATH": f"{fake_bin}:{os.environ.get('PATH', '')}", "ORCA_CLI_COMMAND": str(orca_script)})

        r1 = run_atlas(["dispatch", "forge", "--workspace", str(ws), "--job", "FB-C1", "--worktree", "wt-shared"], env=env)
        self.assertEqual(r1.returncode, 0, r1.stderr)

        # Second live forge on same worktree fails under --strict-worktree
        r2 = run_atlas([
            "dispatch", "forge", "--workspace", str(ws), "--job", "FB-C2",
            "--worktree", "wt-shared", "--strict-worktree",
        ], env=env)
        self.assertEqual(r2.returncode, 2)
        self.assertIn("shares worktree", r2.stderr)

        # Releasing first terminal clears the conflict
        r_rel = run_atlas(["dispatch", "--workspace", str(ws), "--release-terminal", "term_w1"], env=env)
        self.assertEqual(r_rel.returncode, 0, r_rel.stderr)
        r3 = run_atlas([
            "dispatch", "forge", "--workspace", str(ws), "--job", "FB-C3",
            "--worktree", "wt-shared", "--strict-worktree",
        ], env=env)
        self.assertEqual(r3.returncode, 0, r3.stderr)

    def test_lean_8_role_roster_and_flat_dispatch_lint_rule(self):
        r_list = run_atlas(["bots", "list", "--json"])
        self.assertEqual(r_list.returncode, 0, r_list.stderr)
        active = json.loads(r_list.stdout)
        self.assertEqual(set(active.keys()), {"atlas", "forge", "gauge", "grunt", "ledger", "prism", "quill", "scout"})

        r_all = run_atlas(["bots", "list", "--all", "--json"])
        self.assertEqual(r_all.returncode, 0, r_all.stderr)
        all_bots = json.loads(r_all.stdout)
        self.assertIn("helm", all_bots)
        self.assertIn("vex", all_bots)
        self.assertTrue(all_bots["helm"]["_optional"])
        self.assertTrue(all_bots["vex"]["_optional"])

        # Lint must reject a second active dispatcher
        fake_kit = self.root / "fake_kit_flat"
        (fake_kit / "bots").mkdir(parents=True)
        (fake_kit / "models.yaml").write_text("tiers:\n  balanced:\n    claude: sonnet\nmcp_servers: {}\n", encoding="utf-8")
        (fake_kit / "bots" / "rogue.yaml").write_text(
            "name: rogue\nrole: Rogue dispatcher\nagent: claude\nmodel: balanced\n"
            "tools:\n  allow: [Read, Bash(atlas *)]\n  deny: []\n"
            "mcp: []\nskills: []\nwrites_scope: none\nprompt: |\n  Dispatch bots.\n",
            encoding="utf-8",
        )
        r_bad = run_atlas(["bots", "lint", "--kit-root", str(fake_kit), "--json"])
        self.assertEqual(r_bad.returncode, 2)
        self.assertIn("active specialist may not hold dispatch tool", "\n".join(json.loads(r_bad.stdout)["errors"]))


if __name__ == "__main__":
    unittest.main()
