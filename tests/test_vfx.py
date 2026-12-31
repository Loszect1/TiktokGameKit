import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "vfx"
SCRIPT = SKILL / "scripts" / "check_vfx.py"
sys.path.insert(0, str(ROOT / "tools"))
import gamekit

def case(**overrides):
    base = {
        "id": "combat-full",
        "limits": {"peak_alive_particles": 150, "screen_coverage": 0.2},
        "effects": {
            "hit.light": {"flashes_per_second": 0, "shake": False, "reduced_variant": True,
                          "hitstop_ms": 30, "peak_alive_particles": 24, "screen_coverage": 0.04},
            "hit.heavy": {"flashes_per_second": 2, "shake": True, "reduced_variant": True,
                          "hitstop_ms": 70, "peak_alive_particles": 90, "screen_coverage": 0.12},
        },
        "monotonic": [{"metric": "hitstop_ms", "effects": ["hit.light", "hit.heavy"]}],
    }
    base.update(overrides)
    return base

class CheckVfx(unittest.TestCase):
    def run_script(self, document):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "vfx.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(path)],
                                    capture_output=True, text=True, encoding="utf-8")
        return result.returncode, result.stdout + result.stderr

    def test_valid_measurements_pass(self):
        code, output = self.run_script({"cases": [case()]})
        self.assertEqual(code, 0, output)
        self.assertIn("0 failed", output)

    def test_flash_rate_over_three_per_second_fails(self):
        doc = {"cases": [case()]}
        doc["cases"][0]["effects"]["hit.heavy"]["flashes_per_second"] = 4
        code, output = self.run_script(doc)
        self.assertEqual(code, 1, output)
        self.assertIn("flashes_per_second", output)

    def test_shake_without_reduced_variant_fails(self):
        doc = {"cases": [case()]}
        doc["cases"][0]["effects"]["hit.heavy"]["reduced_variant"] = False
        code, output = self.run_script(doc)
        self.assertEqual(code, 1, output)
        self.assertIn("reduced variant", output)

    def test_project_declared_budget_is_enforced(self):
        doc = {"cases": [case()]}
        doc["cases"][0]["effects"]["hit.heavy"]["peak_alive_particles"] = 151
        code, output = self.run_script(doc)
        self.assertEqual(code, 1, output)
        self.assertIn("peak_alive_particles", output)

    def test_no_default_budget_when_project_declares_none(self):
        doc = {"cases": [case(limits={})]}
        doc["cases"][0]["effects"]["hit.heavy"]["peak_alive_particles"] = 10 ** 6
        code, output = self.run_script(doc)
        self.assertEqual(code, 0, output)

    def test_limit_without_measurement_is_invalid_input(self):
        doc = {"cases": [case()]}
        del doc["cases"][0]["effects"]["hit.light"]["screen_coverage"]
        code, output = self.run_script(doc)
        self.assertEqual(code, 2, output)

    def test_tiers_must_strictly_increase(self):
        doc = {"cases": [case()]}
        doc["cases"][0]["effects"]["hit.heavy"]["hitstop_ms"] = 30
        code, output = self.run_script(doc)
        self.assertEqual(code, 1, output)
        self.assertIn("monotonic", output)

    def test_malformed_input_is_rejected(self):
        for bad in ({"cases": []}, {"cases": [{"id": "x", "effects": {}}]},
                    {"cases": [case(), case()]},
                    {"cases": [case(limits={"fps": 60})]}):
            with self.subTest(bad=str(bad)[:60]):
                self.assertEqual(self.run_script(copy.deepcopy(bad))[0], 2)

class SkillPackaging(unittest.TestCase):
    def test_preflight_lists_resources_and_is_ready(self):
        with tempfile.TemporaryDirectory() as folder:
            proj = Path(folder)
            gamekit.init_project(type("Args", (), {"project": proj})())
            res = gamekit.preflight(type("Args", (), {
                "project": proj, "skill": "vfx", "task": None, "offline": True})())
        self.assertEqual(res["status"], "READY")
        for name in ("principles.md", "playbooks.md", "implementation.md", "qa.md"):
            self.assertIn(f"skills/vfx/references/{name}", res["skill_resources"])
        self.assertIn("skills/vfx/scripts/check_vfx.py", res["skill_resources"])

    def test_documented_example_runs_and_links_resolve(self):
        qa = (SKILL / "references" / "qa.md").read_text(encoding="utf-8")
        example = re.search(r"```json\n(.*?)\n```", qa, re.S).group(1)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "example.json"
            path.write_text(example, encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(path)],
                                    capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for md in [SKILL / "workflow.md", *(SKILL / "references").glob("*.md")]:
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", md.read_text(encoding="utf-8")):
                if not target.startswith("http"):
                    self.assertTrue((md.parent / target).resolve().exists(),
                                    f"{md.name} links to missing {target}")

    def test_reuse_determinism_and_before_after_rules_are_documented(self):
        workflow = (SKILL / "workflow.md").read_text(encoding="utf-8")
        for word in ("reuse", "modify", "new", "chưa tra thư viện"):
            self.assertIn(word, workflow)
        impl = (SKILL / "references" / "implementation.md").read_text(encoding="utf-8")
        self.assertIn("không đi vào state được lưu hoặc băm", impl)
        qa = (SKILL / "references" / "qa.md").read_text(encoding="utf-8")
        self.assertIn("TRƯỚC và SAU", qa)
        self.assertIn("Hash trạng thái", qa)

    def test_public_repo_files_contain_no_private_paths(self):
        for path in [SKILL / "workflow.md", *(SKILL / "references").glob("*.md"),
                     ROOT / "docs" / "game-vfx-research-2026.md"]:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"[A-Za-z]:[\\/](?:Users|Projects)", path.name)

    def test_ui_reskin_points_to_vfx_outside_the_pinned_prefix(self):
        workflow = (ROOT / "skills" / "ui-reskin" / "workflow.md").read_text(encoding="utf-8")
        prefix, marker, rest = workflow.partition("\n5. **")
        self.assertTrue(marker)
        self.assertNotIn("vfx", prefix)
        self.assertIn("../vfx/workflow.md", rest)

if __name__ == "__main__":
    unittest.main()
