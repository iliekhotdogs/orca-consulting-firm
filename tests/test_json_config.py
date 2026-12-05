import json
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT_ROOT / "bin"))
import atlas_bots as bots


class JsonConfigMigrationTest(unittest.TestCase):
    def test_stock_kit_uses_json_configs_only(self):
        self.assertTrue((KIT_ROOT / "atlas.json").is_file())
        self.assertTrue((KIT_ROOT / "models.json").is_file())
        self.assertFalse((KIT_ROOT / "atlas.toml").exists())
        self.assertFalse((KIT_ROOT / "models.yaml").exists())
        self.assertEqual(list((KIT_ROOT / "bots").glob("*.yaml")), [])
        self.assertEqual(list((KIT_ROOT / "bots" / "optional").glob("*.yaml")), [])

        ok, errors = bots.lint_bots(KIT_ROOT)
        self.assertTrue(ok, errors)
        cfg = bots.load_config(KIT_ROOT)
        self.assertEqual(cfg["budgets"]["max_parallel_jobs"], 4)
        self.assertFalse(cfg["intake"]["enabled"])

    def test_legacy_yaml_and_toml_fallback_still_loads(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_kit = Path(tmp)
            (fake_kit / "atlas.toml").write_text("[intake]\nenabled = true\n", encoding="utf-8")
            (fake_kit / "models.yaml").write_text(
                "tiers:\n  balanced:\n    codex: gpt-5.3-codex\nmcp_servers: {}\n",
                encoding="utf-8",
            )
            (fake_kit / "bots").mkdir()
            (fake_kit / "bots" / "worker.yaml").write_text(
                "name: worker\nrole: Legacy YAML worker\nagent: codex\nmodel: balanced\n"
                "tools:\n  allow:\n    - Read\n  deny: []\n"
                "mcp: []\nskills: []\ncontext: []\nprompt: |\n  Do work.\n",
                encoding="utf-8",
            )
            self.assertTrue(bots.load_config(fake_kit)["intake"]["enabled"])
            self.assertEqual(bots.resolve_model(bots.load_models(fake_kit), "balanced", "codex"), "gpt-5.3-codex")
            self.assertIn("worker", bots.load_all_bots(fake_kit))


if __name__ == "__main__":
    unittest.main()
