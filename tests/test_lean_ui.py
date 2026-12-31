import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

import test_ui_delta as fixtures

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/ui-reskin/scripts"
sys.path.insert(0, str(SCRIPTS))
import sprite9
import ui_review as qa


class LeanReview(unittest.TestCase):
    def setUp(self):
        self.case = fixtures.TestUIIteration()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()

    def test_release_reuses_only_same_complete_build(self):
        c = self.case
        self.assertEqual(len(c.plan("release-check")["reuse"]), 3)
        c.m["units"]["home"]["sha256"] = fixtures.token("edit")
        self.assertEqual(len(c.plan("release-check")["capture"]), 3)
        c.m["units"]["home"]["sha256"] = fixtures.token("home")
        c.m["revision"] = c.i["revision"] = "R2"
        self.assertEqual(len(c.plan("release-check")["capture"]), 3)
        c.m["mappingComplete"] = False
        with self.assertRaisesRegex(ValueError, "missing mappings"):
            qa.verify(c.m, c.i, c.old, c.e, c.root, "export", "next")

    def test_master_and_variant(self):
        c = self.case
        c.m["master"] = {"version": "draft1", "families": {"button": {"gap": {"min":8,"max":16}}}}
        spec = {"family":"button"}
        c.m["states"]["home"]["instances"] = {"play":spec}
        metrics = c.e["home@small"]["metrics"]
        for value in [7, 17]:
            metrics["play.gap"] = value
            with self.assertRaisesRegex(ValueError, "play.gap"):
                qa.verify(c.m, c.i, None, c.e, c.root, "baseline", "zero")
        metrics["play.gap"] = 12
        c.old = qa.verify(c.m, c.i, None, c.e, c.root, "baseline", "zero")
        spec["override"] = {"gap":{"min":10,"max":14}}
        self.assertEqual(list(c.plan()["capture"]), ["home@small"])
        c.m["master"]["version"] = "draft2"
        self.assertEqual(c.plan()["mode"], "full")
        spec["override"] = {"unknown":{"min":1}}
        with self.assertRaisesRegex(ValueError, "unknown override"):
            c.plan()

    def test_sprite_export(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("optional Pillow")
        root = self.case.root
        src = root/"sprites.json"
        asset = root/"frame.png"
        asset.write_bytes(fixtures.PNG(12, 12))
        item = {"id":"panel","file":asset.name,"kind":"ui-slice","insets":[2,2,2,2]}
        data = {"id":"test","slices":[item],"sliceScope":["panel"],
                "icons":[{"id":"star","file":asset.name,"kind":"ui-icon"}],"iconScope":["star"]}
        out = root/"packed"
        src.write_text(json.dumps(data))
        sprite9.build(src, out)
        self.assertEqual(len(list(out.iterdir())), 5)
        with Image.open(out/"ui-icons.png") as img, Image.open(asset) as original:
            self.assertEqual(img.crop((2,2,14,14)).tobytes(), original.convert("RGBA").tobytes())
        with self.assertRaises(FileExistsError):
            sprite9.build(src, out)
        for key, value in [("insets",[9,2,9,2]), ("kind","pet"), ("file","../outside.png")]:
            with self.subTest(key=key):
                data["slices"] = [{**item,key:value}]
                with self.assertRaises(ValueError):
                    sprite9.pack_group(data, root, "slices")
        if shutil.which("node"):
            subprocess.run(["node","-e", """
const a=require('node:assert/strict'), rt=require('./sprite9-runtime.js');
const s=require('./ui-slices.json'), i=require('./ui-icons.json');
rt.adapter(s,i,{slices:{width:s.size.w,height:s.size.h},icons:{width:i.size.w,height:i.size.h}});
const q=rt.parts(s.frames.panel,[0,0,80,30]);
a.equal(q.length,9);
a.deepEqual(q[8].slice(4),[78,28,2,2]);
a.throws(()=>rt.parts(s.frames.panel,[0,0,4,4]));
"""], cwd=out, check=True)


    def test_original_workflow_prefix(self):
        import hashlib
        workflow = (SCRIPTS.parent / "workflow.md").read_text(encoding="utf-8")
        prefix, marker, _ = workflow.partition("\n5. **")
        self.assertTrue(marker)
        self.assertEqual(hashlib.sha256(prefix.encode()).hexdigest(),
                         "61acac7b6545994aced232e84dfca320fe30e914da9c674edf8fa8a40366708f")

    @unittest.skipUnless(shutil.which("node"), "optional Node adapter")
    def test_documented_cli_with_fixture_adapter(self):
        import re
        root = self.case.root
        doc = (SCRIPTS.parent/"references/lean-ui.md").read_text(encoding="utf-8")
        sprites, source, index, bindings = re.findall(r"~~~json\n(.*?)\n~~~", doc, re.S)
        for name, body in [("map", source), ("index", index), ("bindings", bindings)]:
            (root/(name+".json")).write_text(body, encoding="utf-8")
        for file in ("src/play.js", "fonts/ui.ttf"):
            path = root/"game"/file
            path.parent.mkdir(parents=True)
            path.write_bytes(b"fixture")
        (root/"mock.png").write_bytes(fixtures.PNG(390,844))
        (root/"adapter.cjs").write_text("""
module.exports.open=async ({view})=>({
  settle(){}, close(){}, errors(){return []},
  inspect(){return {game:'puzzle',revision:'r1',route:'home',view,
    observed:{screen:'Home'},metrics:{overflow:0,'play.height':80,'play.gap':20}}},
  exercise(){return {play:'Gameplay'}},
  png(){return require('fs').readFileSync('mock.png')}
});
""", encoding="utf-8")
        for line in re.findall(r"~~~sh\n(.*?)\n~~~", doc, re.S)[1].splitlines():
            exe, script, *args = line.split()
            proc = subprocess.run([sys.executable if exe=="python" else "node",
                                   str(SCRIPTS/script), *args], cwd=root, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        ledger = qa.load(root/"ledger1.json")
        self.assertEqual(ledger["fresh"], 1)
        self.assertFalse(ledger["artistApproved"])
