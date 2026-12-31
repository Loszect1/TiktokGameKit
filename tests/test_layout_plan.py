import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "ui-reskin"
sys.path.insert(0, str(ROOT / "scripts"))
import check_layout as layout


def examples():
    doc = (ROOT / "references/technical-qa.md").read_text(encoding="utf-8")
    return [json.loads(part.split("```")[0]) for part in doc.split("```json")[1:]]


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.legacy, self.data = examples()
        self.plan = self.data["plan"]
        self.left = self.data["cases"][1]["rects"]

    def result(self):
        return layout.audit(self.data)

    def test_documented_examples(self):
        self.assertEqual(layout.verify(self.legacy), (4, 1, []))
        self.assertEqual(self.result().status, "PASS")

    def test_legacy_gap_padding_and_size(self):
        case = self.legacy["cases"][0]
        case["rects"]["wallet.visual"] = [0, 30, 146, 20]
        self.assertEqual(len(layout.verify(self.legacy)[2]), 3)

    def test_hit_only_conflict(self):
        self.left["pull"] = [225, 106, 69, 52]
        self.assertEqual(self.result().failures, ["left: shop.hit vs pull, gap 0"])

    def test_visual_only_zone(self):
        self.left["player"] = [290, 106, 4, 52]
        self.assertEqual(self.result().status, "PASS")
        self.left["player"][2] += 1
        self.assertEqual(self.result().failures, ["left: shop.visual vs player, gap 0"])

    def test_owner_exempts_only_own_hit(self):
        self.plan["zones"]["pull"]["owner"] = "shop"
        self.left["pull"] = [290, 106, 52, 52]
        self.assertEqual(self.result().status, "PASS")
        self.left["pull"] = [290, 42, 52, 116]
        self.assertEqual(self.result().failures, ["left: pause.hit vs pull, gap 0"])

    def test_gap_and_min_size(self):
        self.plan["gap"] = 12
        self.assertEqual(self.result().status, "PASS")
        self.plan["gap"] = 13
        self.left["shop.hit"][2] = 47
        self.assertEqual(sum("gap 13" in f for f in self.result().failures), 2)
        self.assertTrue(any("below" in f for f in self.result().failures))

    def test_safe_bounds_include_hit_and_effects(self):
        self.left["safe"][2] = 341
        self.assertEqual(self.result().failures, ["left: shop.hit outside safe", "left: pause.hit outside safe"])
        self.left["score.visual"][1] = 29
        self.assertIn("left: score.visual outside safe", self.result().failures)

    def test_advisory_and_group_delta(self):
        self.left["flight"] = [120, 50, 10, 10]
        self.left["shop.visual"] = [292, 110, 48, 44]
        report = self.result()
        self.assertEqual(report.status, "WARNING")
        self.assertEqual(len(report.warnings), 2)

    def test_stability_tolerance(self):
        self.left["shop.visual"][0] += 1
        self.assertEqual(self.result().status, "PASS")
        self.left["shop.visual"][0] += 1
        self.assertEqual(len(self.result().failures), 1)

    def test_coverage_and_priority(self):
        self.plan["viewports"].append("tablet")
        self.plan["states"].append("right")
        del self.left["player"], self.left["shop.hit"]
        self.assertEqual(len(self.result().missing), 6)
        self.assertEqual(self.result().status, "UNVERIFIED")
        self.left["score.visual"][0] = -1
        self.assertEqual(self.result().status, "FAIL")
        self.assertEqual(len(self.result().missing), 6)

    def test_no_measurements(self):
        self.data["cases"] = []
        self.assertEqual(self.result().status, "UNVERIFIED")
        self.assertEqual(len(layout.verify(self.data)[2]), 2)

    def test_unplanned_hit_is_not_silently_ignored(self):
        self.left["score.hit"] = self.left["pull"]
        self.assertEqual(self.result().status, "UNVERIFIED")
        self.assertIn("score.hit", self.result().missing[0])

    def test_two_distinct_viewports_do_not_share_stability(self):
        compact = examples()[1]["cases"]
        for case in compact:
            case["id"] += "-compact"
            case["viewport"] = "compact"
            for key in ("shop.visual", "shop.hit"):
                case["rects"][key][0] -= 12
        self.plan["viewports"].append("compact")
        self.data["cases"].extend(compact)
        self.assertEqual(self.result().status, "PASS")

    def test_manual_checks_with_plan(self):
        self.data["cases"][1]["separate"] = [
            {"a": "score.visual", "b": "pause.visual", "axis": "x", "gap": 49}]
        self.assertEqual(self.result().status, "FAIL")

    def test_invalid_input(self):
        for key, bad in (("gap", -1), ("gap", True), ("gap", float("nan")),
                         ("states", ["idle", "idle"]), ("zones", {"pull": {"kind": "typo"}}),
                         ("zones", {"pull": {"kind": "input", "owner": "score"}}),
                         ("controls", {"shop": {"hit": [0, 42]}})):
            with self.subTest(key=key, value=bad):
                original = self.plan[key]
                self.plan[key] = bad
                with self.assertRaises(ValueError):
                    self.result()
                self.plan[key] = original

    def test_duplicate_sample_and_empty_geometry(self):
        self.data["cases"][1]["state"] = "idle"
        with self.assertRaises(ValueError):
            self.result()
        self.data["cases"][1]["state"] = "pull-left"
        self.left["pull"][2] = 0
        with self.assertRaises(ValueError):
            self.result()

    def test_cli_status_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "measurements.json"
            def run(data, expected, word):
                source.write_text(json.dumps(data), encoding="utf-8-sig")
                proc = subprocess.run([sys.executable, "-B", layout.__file__, str(source)],
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, expected, proc.stderr)
                self.assertIn(word, proc.stdout + proc.stderr)

            run(self.data, 0, "PASS")
            self.left["flight"] = self.left["score.visual"]
            run(self.data, 0, "WARNING")
            del self.left["pull"]
            run(self.data, 3, "UNVERIFIED")
            self.left["player"] = self.left["score.visual"]
            run(self.data, 1, "FAIL")
            run({"cases": []}, 2, "Invalid measurements")


class DataTests(unittest.TestCase):
    def test_lookup_integrity(self):
        def rows(name):
            with (ROOT.parent / "ui-audit" / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as data:
                records = list(csv.DictReader(data, strict=True))
            self.assertTrue(records)
            for record in records:
                self.assertNotIn(None, record)
                self.assertTrue(all(v and v.strip() for v in record.values()))
            return records

        genres = rows("game-genres")
        rules = rows("gameplay-layout-rules")
        keys = {g["mechanic"] for g in genres}
        self.assertEqual(len(keys), len(genres))
        self.assertEqual(keys | {"all"}, {r["mechanic"] for r in rules})
        self.assertEqual({r["priority"] for r in rows("button-priority")}, {f"P{i}" for i in range(5)})
        for rule in rules + rows("ui-anti-patterns"):
            self.assertIn(rule["severity"], {"critical", "high", "medium"})


if __name__ == "__main__":
    unittest.main()
