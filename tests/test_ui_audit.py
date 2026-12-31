"""Regression cases for partial UI reskins. Fixtures also validate the documented JSON."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "ui-audit"
sys.path.insert(0, str(ROOT / "scripts"))
import check_ui_coverage as ui


class CoverageTests(unittest.TestCase):
    def setUp(self):
        doc = (ROOT / "references/ui-inventory.md").read_text(encoding="utf-8")
        self.plan, self.review = [
            json.loads(block.split("```")[0], object_pairs_hook=ui.unique_object)
            for block in doc.split("```json")[1:]
        ]

    def audit(self):
        return ui.audit(self.plan, self.review, "r21")

    def test_complete_game_and_preflight(self):
        self.assertEqual(ui.audit(self.plan).code, 0)
        self.assertEqual(self.audit().code, 0)

    def test_hud_only_review(self):
        del self.review["screens"]["shop"]
        del self.review["assets"]["buy"], self.review["assets"]["buy.locked"]
        report = self.audit()
        self.assertEqual(report.code, 3)
        self.assertIn("screens: missing shop", report.missing)
        self.assertIn("assets: missing buy.locked", report.missing)
        self.assertIn("State QA: 1/2 screens, 1/3 states", report.summary)

    def test_hud_only_inventory_against_full_source(self):
        del self.plan["screens"]["shop"]
        del self.plan["assets"]["buy"], self.plan["assets"]["buy.locked"]
        self.assertIn("screens: inventory 1, discovery 2", ui.audit(self.plan).errors)

    def test_hidden_state(self):
        del self.review["screens"]["shop"]["locked"]
        self.assertIn("shop: missing locked", self.audit().missing)

    def test_shared_asset_requires_each_consumer(self):
        self.review["screens"]["shop"]["ready"]["assets"].remove("coin")
        self.assertIn("shop/ready: missing coin", self.audit().missing)

    def test_wrong_sprite_for_locked(self):
        self.review["screens"]["shop"]["locked"]["assets"] = ["coin", "buy"]
        result = self.audit()
        self.assertEqual(result.code, 1)
        self.assertIn("shop/locked: unexpected buy", result.errors)
        self.assertIn("shop/locked: missing buy.locked", result.missing)

    def test_rescan_detects_additions(self):
        self.review["screens"]["reward"] = {}
        self.review["assets"]["reward.icon"] = {}
        self.review["screens"]["shop"]["sold_out"] = {}
        self.assertCountEqual(self.audit().errors, [
            "screens: unexpected reward", "shop: unexpected sold_out",
            "assets: unexpected reward.icon"])

    def test_no_silent_exemptions(self):
        self.review["assets"]["buy"]["action"] = "preserve"
        self.assertEqual(self.audit().code, 1)
        self.plan["assets"]["buy"]["action"] = "preserve"
        self.assertEqual(self.audit().code, 3)
        self.plan["assets"]["buy"]["reason"] = "Artist exception B"
        self.assertEqual(self.audit().code, 0)
        self.plan["assets"]["buy"]["action"] = "exclude"
        self.assertIn("buy: excluded but used", self.audit().errors)

    def test_orphan_and_missing_source(self):
        self.plan["assets"]["old"] = {"action": "reskin"}
        self.assertIn("old: missing screen/state binding", self.audit().missing)
        self.assertIn("old: missing source", self.audit().missing)

    def test_no_runtime_or_gallery_or_asset_evidence(self):
        self.review["screens"]["shop"]["locked"].pop("runtime")
        self.review["screens"]["hud"]["play"]["gallery"] = " "
        self.review["assets"]["coin"]["evidence"] = ""
        report = self.audit()
        self.assertEqual(report.code, 3)
        self.assertEqual(len(report.missing), 3)

    def test_unresolved_and_failed_states(self):
        self.plan["unresolved"] = ["remote bundle"]
        self.review["unresolved"] = ["missing DLC"]
        self.review["screens"]["shop"]["ready"]["status"] = "pending"
        self.assertEqual(len(self.audit().missing), 3)
        self.review["screens"]["shop"]["ready"]["status"] = "fail"
        self.assertEqual(self.audit().code, 1)

    def test_missing_scan_or_unknown_total(self):
        self.plan["discovery"]["totals"]["states"] = None
        self.review["rescan"] = ""
        self.plan["discovery"]["outside_gameplay"] = ""
        self.assertEqual(len(self.audit().missing), 3)

    def test_stale_results(self):
        self.assertEqual(ui.audit(self.plan, self.review, "r22").code, 1)
        self.review["inventory_id"] = "other"
        self.assertEqual(self.audit().code, 1)

    def test_empty_or_duplicate_cannot_pass(self):
        with self.assertRaises(ValueError):
            ui.audit(ui.load(ROOT / "assets/templates/UI_INVENTORY.json"))
        with self.assertRaises(ValueError):
            ui.unique_object([("shop", 1), ("shop", 2)])
        self.plan["screens"]["shop"]["states"]["ready"] = ["coin", "coin"]
        with self.assertRaises(ValueError):
            self.audit()

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "original.json"
            review = Path(directory) / "review.json"
            plan.write_text(json.dumps(self.plan), encoding="utf-8-sig")

            def run(*args):
                review.write_text(json.dumps(self.review), encoding="utf-8")
                return subprocess.run([sys.executable, "-B", ui.__file__, str(plan), *args],
                                      capture_output=True, text=True)

            self.assertIn("implementation not checked", run().stdout)
            self.assertEqual(run(str(review)).returncode, 2)
            self.assertEqual(run(str(review), "--build", "r21").returncode, 0)
            self.assertEqual(run(str(review), "--build", "r22").returncode, 1)
            self.review["screens"] = {}
            self.assertEqual(run(str(review), "--build", "r21").returncode, 3)


if __name__ == "__main__":
    unittest.main()
