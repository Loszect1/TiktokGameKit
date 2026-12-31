"""Test automatic QA selection, source mapping, immutable versions and evidence reuse."""
import copy
import json
import sys
import unittest
from pathlib import Path

import test_ui_delta as fx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/ui-reskin/scripts"))
import bind_ui
import ui_review as q
import quality_gate

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None


class ReviewDepth(unittest.TestCase):
    def setUp(self):
        self.case = fx.TestUIIteration()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()

    def test_standard_delta_and_escalation(self):
        c = self.case
        c.m["units"]["home"]["sha256"] = fx.token("new")
        self.assertEqual(c.plan()["tier"],"standard")
        c.m["risks"] = ["changed-geometry"]
        self.assertEqual(c.plan()["tier"],"deep")
        self.assertEqual(c.plan()["mode"],"full")
        c.m.pop("risks")
        c.m["layoutContractSha256"] = fx.token("layout")
        self.assertEqual(c.plan()["tier"],"deep")

    def test_unfinished_or_modified_record(self):
        c = self.case
        c.old["guard"] = "PENDING"
        self.assertEqual(len(c.plan()["capture"]),3)
        c.old["guard"] = "VERIFIED"
        c.old["qualityHash"] = q.sig(c.old)
        self.assertEqual(len(c.plan()["reuse"]),3)
        c.old["fresh"] = 0
        with self.assertRaisesRegex(ValueError,"quality record"):
            c.plan()

    @unittest.skipUnless(Draft202012Validator,"requires jsonschema")
    def test_mapping_versions_and_exact_patch(self):
        c = self.case
        path = c.root/"master.json"
        master = q.load(bind_ui.cg.ROOT/"assets/templates/UI_COMPONENT_MASTER.example.json")
        master["system"]["reference"] = [1920,1080]
        path.write_text(json.dumps(master))
        scene = dict(game=c.m["game"],revision=c.m["revision"],components=copy.deepcopy(master["components"]),
                     states={"home":{},"play":{"tool":{"component":"booster","state":"enabled"}},
                             "settings":{"track":{"component":"progressBar","state":"progress"}}})
        m,base = bind_ui.bind(copy.deepcopy(c.m),scene,path)
        self.assertFalse(base["overrides"])
        table,glob = q.cases(m,c.i)
        scene["components"]["booster"]["art"]["fill"]="#ffffff"
        updated,snap = bind_ui.bind(copy.deepcopy(c.m),scene,path,previous=m)
        t2,g2 = q.cases(updated,c.i)
        self.assertEqual(glob,g2)
        self.assertEqual([k for k in table if table[k]!=t2[k]],["play@small"])
        self.assertEqual(snap["overrides"],{"/components/booster/art/fill":"#ffffff"})
        master["system"]["reference"]=[1080,1920]
        path.write_text(json.dumps(master))
        with self.assertRaisesRegex(ValueError,"new version"):
            bind_ui.bind(copy.deepcopy(c.m),scene,path,previous=m)
        master["version"]="1.0.1"
        path.write_text(json.dumps(master))
        new,_=bind_ui.bind(copy.deepcopy(c.m),scene,path,previous=m)
        self.assertNotEqual(q.cases(new,c.i)[1],glob)
        del scene["states"]["settings"]
        with self.assertRaisesRegex(ValueError,"scene states"):
            bind_ui.bind(copy.deepcopy(c.m),scene,path)

    def test_missing_measurements_never_pass_as_deep(self):
        c = self.case
        c.m["risks"]=["shape"]
        ledger=q.verify(c.m,c.i,None,c.e,c.root,"baseline","zero")
        side=dict(map="map.json",index="index.json",evidenceRoot=".")
        for k,v in [("map",c.m),("index",c.i)]:
            (c.root/side[k]).write_text(json.dumps(v))
        with self.assertRaisesRegex(ValueError,"requires renderer"):
            quality_gate.audit(c.root,{"next":side},ledger)
