import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "skills" / "ui-audit"
RESKIN = ROOT / "skills" / "ui-reskin"
sys.path.insert(0, str(ROOT / "tools"))
import gamekit


def preflight(skill):
    with tempfile.TemporaryDirectory() as folder:
        proj = Path(folder)
        gamekit.init_project(type("Args", (), {"project": proj})())
        return gamekit.preflight(type("Args", (), {
            "project": proj, "skill": skill, "task": None, "offline": True})())


class UiAuditPackaging(unittest.TestCase):
    def test_preflight_lists_resources_and_is_ready(self):
        res = preflight("ui-audit")
        self.assertEqual(res["status"], "READY")
        for rel in ("workflow.md", "references/ui-inventory.md", "references/gameplay-layout.md",
                    "references/button-placement.md", "references/touch-interaction.md",
                    "scripts/check_ui_coverage.py", "data/game-genres.csv",
                    "assets/templates/UI_INVENTORY.json"):
            if rel.startswith("data/"):
                self.assertTrue((AUDIT / rel).is_file(), rel)
            else:
                self.assertIn(f"skills/ui-audit/{rel}", res["skill_resources"])

    def test_ui_reskin_preflight_stays_compact(self):
        res = preflight("ui-reskin")
        self.assertEqual(res["status"], "READY")
        self.assertLess(len(json.dumps(res)), 2000)

    def test_links_resolve_in_both_skills(self):
        for base in (AUDIT, RESKIN):
            for md in [base / "workflow.md", *(base / "references").glob("*.md"),
                       *(base / "assets" / "templates").glob("*.md")]:
                text = md.read_text(encoding="utf-8")
                for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                    if not target.startswith("http"):
                        self.assertTrue((md.parent / target).resolve().exists(),
                                        f"{md.relative_to(ROOT)} links to missing {target}")

    def test_public_repo_files_contain_no_private_paths(self):
        for base in (AUDIT, RESKIN):
            for path in [base / "workflow.md", *(base / "references").glob("*.md")]:
                self.assertNotRegex(path.read_text(encoding="utf-8"),
                                    r"[A-Za-z]:[\\/](?:Users|Projects)", path.name)

    def test_audit_skill_never_edits_or_approves(self):
        skill = (AUDIT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("never edits game source", skill)
        self.assertIn("never approves a layout", skill)
        workflow = (AUDIT / "workflow.md").read_text(encoding="utf-8")
        self.assertIn("không tự áp dụng", workflow)


class UiReskinGatesAndAutopilot(unittest.TestCase):
    def setUp(self):
        self.workflow = (RESKIN / "workflow.md").read_text(encoding="utf-8")
        self.gallery = (RESKIN / "references" / "gallery-approval.md").read_text(encoding="utf-8")

    def test_layout_gate_is_separate_from_style_choice(self):
        self.assertIn("| L. Duyệt layout |", self.workflow)
        self.assertIn("Một lựa chọn style không duyệt việc dời nút", self.workflow)
        self.assertIn("duyệt layout", self.workflow)
        self.assertIn("giữ layout gốc", self.workflow)

    def test_ui_reskin_links_to_audit_and_keeps_vfx_outside_pinned_prefix(self):
        self.assertIn("../ui-audit/workflow.md", self.workflow)
        prefix, marker, rest = self.workflow.partition("\n5. **")
        self.assertTrue(marker)
        self.assertNotIn("vfx", prefix)
        self.assertIn("../vfx/workflow.md", rest)

    def test_autopilot_requires_recorded_authorization_and_never_approves(self):
        section = self.workflow.split("**Autopilot (ủy quyền thường trực).**", 1)[1]
        self.assertIn("ghi sẵn ai ủy quyền, ngày và phạm vi", section)
        self.assertIn("auto-decision (standing authorization)", section)
        self.assertIn("AI không bao giờ ghi `approvals[]` thay Artist", section)
        self.assertIn("agent-autoqa", section)
        self.assertIn("Ngoại lệ duy nhất cho câu", section)
        # the original gate text above the new section still says "tự làm hết" does not open a gate
        original_gate = self.workflow.split("## Quy trình 8 bước", 1)[0]
        self.assertIn('"Tự làm hết", "tự chọn" hoặc lời giao việc tương tự không mở gate.', original_gate)

    def test_auto_qa_is_kept_apart_from_artist_approvals(self):
        template = json.loads((RESKIN / "assets" / "templates" / "UI_APPROVALS.json").read_text(encoding="utf-8"))
        self.assertEqual(template["auto_qa"], [])
        self.assertEqual(template["approvals"], [])
        self.assertIn("không đưa vào `approvals[]`", self.gallery)
        self.assertIn("không thay nút Approve của Artist", self.gallery)

    def test_gallery_has_full_game_and_hud_overlay_sections(self):
        self.assertIn("## Đối chiếu toàn bộ UI", self.gallery)
        self.assertIn("## Đối chiếu HUD trong bản review", self.gallery)
        self.assertIn("không nhận raycast", self.gallery)


if __name__ == "__main__":
    unittest.main()
