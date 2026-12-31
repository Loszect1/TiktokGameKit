import json
import shutil
import sys
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/ui-reskin/scripts'))
import layout_guard as guard
import ui_review as review
import test_ui_delta as fixtures


def node(x):
    return {"ink":[x,0,20,20],"inner":[x,0,20,20]}


class ContractTests(unittest.TestCase):
    def test_AL13_distributed_and_original_fixed_gap(self):
        rule=dict(kind="distributed",parent="bar",items=["a","b","c"],axis="x",mode="space-evenly",min=24,max=32)
        nodes={"bar":{"inner":[0,0,180,20]},"a":node(30),"b":node(80),"c":node(130)}
        guard.geometry(rule,nodes,1)
        guard.geometry(dict(kind="gap",a="a",b="b",axis="x",value=30),nodes,1)
        nodes["c"]=node(133)
        with self.assertRaises(ValueError):
            guard.geometry(rule,nodes,1)

    def test_AL15_auto_spec_invalidates_only_affected_state(self):
        m,index=fixtures.maps(2)
        old,_=review.cases(m,index)
        m["states"]["home"]["autoLayout"]={"spec":{"id":"bar","gap":15}}
        new,_=review.cases(m,index)
        self.assertEqual(set(k for k in new if new[k]!=old[k]),{"home@small","home@tall"})


@unittest.skipUnless(shutil.which("node"), "Node 18+ required for Auto Layout")
class EngineTests(unittest.TestCase):
    def test_AL01_to_AL17(self):
        out=subprocess.check_output(["node",str(ROOT/"tests/auto_layout.cjs")])
        self.assertGreaterEqual(json.loads(out)["passed"],14)

    def test_AL14_authorized_reflow_requires_measured_position(self):
        config=dict(spec=dict(id="container",gap=10,children=[
            dict(id="first",component="button"),dict(id="second",component="icon")]))
        row=dict(bitmap=[200,100],view=dict(safeInsets=[0]*4))
        components={k:dict(geo=dict(width=30,height=30)) for k in ("button","icon")}
        actual=dict(first=dict(component="button",rect=[0,0,30,30]),second=dict(component="icon",rect=[40,0,30,30]))
        guard.auto_layout(config,row,components,actual)
        components["button"]["geo"]["width"]=56
        actual["first"]["rect"][2]=56
        with self.assertRaisesRegex(ValueError,"unauthorized reflow"):
            guard.auto_layout(config,row,components,actual)
        actual["second"]["rect"][0]=66
        guard.auto_layout(config,row,components,actual)
        actual["second"]["rect"][1]=4
        with self.assertRaisesRegex(ValueError,"unauthorized reflow"):
            guard.auto_layout(config,row,components,actual)

    def test_AL18_runtime_receipts_dynamic_coverage(self):
        c=fixtures.TestUIIteration()
        self.addCleanup(c.doCleanups)
        c.setUp()
        c.m["states"]["home"]["autoLayout"]={"spec":{"id":"bar","collection":{"key":"items","template":{"width":20,"height":20}}},
                "data":{"items":[{"id":"one"},{"id":"two"}]}}
        row=c.e["home@small"]
        rects={"bar":[0,0,320,568],"bar.one":[0,0,20,20],"bar.two":[20,0,20,20]}
        row["details"]={"auto":{"shot":row["imageSha256"],"rects":rects}}
        def verify():
            review.verify(c.m,c.i,None,c.e,c.root,"baseline","zero")
        verify()
        rects.pop("bar.one")
        with self.assertRaisesRegex(ValueError,"dynamic node"):
            verify()
