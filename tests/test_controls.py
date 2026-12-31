"""Exercise the shipped layout engine, including replay of observed font sizes."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/ui-reskin/scripts'))
import layout_guard as guard


@unittest.skipUnless(shutil.which("node"), "Node 18+ required for control replay")
class ControlTests(unittest.TestCase):
    def test_controls(self):
        output = subprocess.check_output(['node', str(ROOT / 'tests/controls.cjs')])
        self.assertGreaterEqual(json.loads(output)['passed'], 26)

    def test_controls_integration(self):
        output = subprocess.check_output(['node', str(ROOT / 'tests/controls_integration.cjs')])
        self.assertGreaterEqual(json.loads(output)['passed'], 12)

    def test_replay_rejects_wrong_control_font_and_width(self):
        script = """
const L=require('./skills/ui-reskin/assets/layout.js');
const metrics=Object.create(null);
const measure=L.recordMetrics((s,z)=>({width:s.length*z*.5,baseline:.8*z,descent:.1*z}),metrics);
const spec={id:'row',controls:{items:[{id:'a',label:'Go'},{id:'b',label:'Watch video',icon:{}}]}};
const layout={artist:{a:{sidePadding:18}}};
const result=L.create(measure).layout(spec,{width:432,height:200},{layout});
const rects={},fontSizes={};
for(const [id,r] of Object.entries(result.rects)){
  rects[id]=r.rect;
  if(r.fontPixels!=null)fontSizes[id]=r.fontPixels;
}
console.log(JSON.stringify({config:{spec,layout,metrics},auto:{rects,fontSizes,shot:'sample'}}));
"""
        fixture = json.loads(subprocess.check_output(['node', '-e', script], cwd=ROOT))
        config,auto = fixture['config'],fixture['auto']
        row = dict(bitmap=[432,200],view=dict(safeInsets=[0]*4),
                   imageSha256='sample',details=dict(auto=auto))
        r = guard.auto_layout(config,row)
        self.assertEqual(r['a']['labelSize'],r['b']['labelSize'])
        config['verifyControlText'] = True
        auto['controlTexts'] = {k: chr(10).join(r[k]['text']['lines']) for k in auto['fontSizes']}
        guard.auto_layout(config,row)
        auto['controlTexts']['a.line0'] = '...'
        with self.assertRaisesRegex(ValueError, "wrong rendered text"):
            guard.auto_layout(config,row)
        auto['controlTexts']['a.line0'] = 'Go'
        auto['fontSizes']['b.line0'] += 1
        with self.assertRaisesRegex(ValueError, "wrong rendered font"):
            guard.auto_layout(config,row)
        auto['fontSizes']['b.line0'] -= 1
        auto['rects']['a'][2] += 4
        with self.assertRaisesRegex(ValueError, "incorrect placement"):
            guard.auto_layout(config,row)
