"""Independent regression tests; fixture dimensions are not production defaults."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
try:
    import jsonschema
    from PIL import Image
except ImportError as exc:
    raise unittest.SkipTest("Deep QA requires Pillow + jsonschema") from exc
R=Path(__file__).resolve().parents[1];S=R/'skills/ui-reskin';sys.path.insert(0,str(S/'scripts'))
import layout_guard as g
import component_guard as cg
import ui_review as q

def nd(role,x,y,w,h,data=None):
    n=dict(role=role,inner=[x,y,w,h],ink=[x,y,w,h])
    if data is not None:n['dataId']=data
    return n

class SemanticLayout(unittest.TestCase):
    def setUp(self):
        self.cfg=q.load(S/'assets/templates/UI_LAYOUT_CONTRACT.example.json')
        self.spec=self.cfg['families']['inviteList']
        self.nodes=dict(safe=nd('safeArea',0,0,1080,1920),shell=nd('popupShell',140,220,800,652),
          title=nd('titleFrame',365,236,350,100),panel=nd('contentPanel',190,380,700,340),list=nd('itemGroup',210,400,660,300),
          slot=nd('itemRow',210,400,660,72,'row1'),actions=nd('actionRow',340,750,400,78),button=nd('button',340,750,400,78),
          icon=nd('icon',484,776,26,26),label=nd('label',522,776,74,26))
        self.r=dict(game='demo',revision='revA',state='invite',route='home/invite',bitmap=[1080,1920],imageSha256='fixturehash')
        self.obs=dict(game='demo',revision='revA',state='invite',route='home/invite',shot='fixturehash',nodes=self.nodes,actions={})
        self.geom={**self.spec,'actions':{}}
    def verify(self):return g.observe(self.geom,self.obs,self.r,None)
    def bad(self,f):
        with self.assertRaises((ValueError,KeyError,TypeError)):f()
    def test_five_levels_and_different_yx(self):
        g.validate(self.cfg,['invite','inviteSparse']);self.assertEqual(self.verify(),(9,0))
    def test_missing_real_state_requires_reason(self):
        self.bad(lambda:g.validate(self.cfg,['invite','inviteSparse','debug']))
        self.cfg['states']['debug']={'notApplicable':'dev-only fixture, player cannot open'};g.validate(self.cfg,['invite','inviteSparse','debug'])
    def test_color_alias_requires_explicit_binding(self):
        self.spec['legacyAliases']={'white-frame':'panel'};g.validate(self.cfg,['invite','inviteSparse'])
        self.spec['roles']['panel']='white';self.bad(lambda:g.validate(self.cfg,['invite','inviteSparse']))
    def test_alias_ambiguity_rejected(self):
        self.spec['legacyAliases']={'list':'panel'};self.bad(lambda:g.validate(self.cfg,['invite','inviteSparse']))
    def test_color_change_not_a_role_change(self):
        before=self.verify();self.spec['legacyAliases']={'old-ivory-art':'panel','old-cyan-art':'panel'};self.assertEqual(self.verify(),before)
    def test_gap_cannot_substitute_for_padding(self):
        self.nodes['list']['inner'][0]-=17;self.nodes['list']['ink'][0]-=17;self.bad(self.verify)
    def test_measure_inner_not_uncropped_source(self):
        self.nodes['panel']['inner']=[195,385,690,330];self.bad(self.verify)
    def test_unexplained_large_gap_fails_even_without_overlap(self):
        rule=self.spec['relations'][-1];g.geometry(rule,self.nodes,1)
        self.nodes['actions']['ink'][1]+=75;self.bad(lambda:g.geometry(rule,self.nodes,1))
    def test_rhs_limit_for_inside_panel(self):
        rule={'kind':'rhythm','basis':'panel','dimension':'height','from':{'node':'panel','box':'inner','edge':'top'},'to':{'node':'slot','box':'ink','edge':'top'},'range':[.04,.1]}
        g.geometry(rule,self.nodes,1);self.nodes['slot']['ink'][1]+=65;self.bad(lambda:g.geometry(rule,self.nodes,1))
    def test_popup_can_be_intentionally_asymmetric(self):
        z=self.spec['relations'][3];self.nodes['title']['ink'][1]-=44;g.geometry({**z,'ratio':2},self.nodes,1);self.bad(lambda:g.geometry(z,self.nodes,1))
    def test_slot_stability_when_sparse_or_renumbered(self):
        z=self.spec['relations'][5];g.geometry(z,self.nodes,1);self.nodes['slot']['dataId']='row2';self.bad(lambda:g.geometry(z,self.nodes,1));self.nodes['slot']['dataId']='row1';self.nodes['slot']['ink'][0]+=5;self.bad(lambda:g.geometry(z,self.nodes,1))
    def test_responsive_once_not_twice(self):
        self.r['bitmap']=[540,960]
        for n in self.nodes.values():
            for k in ('inner','ink'):n[k]=[t*.5 for t in n[k]]
        self.verify();self.nodes['label']['inner'][0]-=9;self.nodes['label']['ink'][0]-=9;self.bad(self.verify)
    def test_button_group_does_not_sacrifice_font_or_bump_icon(self):
        self.nodes['label']['ink'][2]+=60;self.bad(self.verify)
    def test_foreign_screenshot_and_role_rejected(self):
        self.obs['shot']='other';self.bad(self.verify);self.obs['shot']='fixturehash';self.nodes['panel']['role']='button';self.bad(self.verify)
    def test_action_coverage_not_satisfiable_by_empty_list(self):
        self.bad(lambda:g.observe(self.spec,self.obs,self.r,None))
    def test_legacy_master_and_pin(self):
        m=q.load(S/'assets/templates/UI_COMPONENT_MASTER.example.json');cg.validate(m);m['layoutContractSha256']='x';self.bad(lambda:cg.validate(m))
        m['layoutContractSha256']='d'*64;cg.validate(m)
    def test_trusted_input_pointer_callback_clip_route(self):
        plan=self.spec['actions']['lastRow']
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);im=Image.new('RGB',(320,568));im.save(d/'probe.png')
            desc={'file':'probe.png','sha256':q.hashfile(d/'probe.png')}
            rec={**plan,'trusted':True,'dispatch':'slot','chronology':['resize-settled','scroll-settled','pointerdown','pointerup','observed-outcome'],
                 'pointer':[99,175],'hit':[80,155,100,40],'clip':[55,100,215,130],
                 'pre':desc,'post':desc,'source':'browser-pointer','targetRevision':'r2','startRoute':'home/invite',
                 'endRoute':'detail','viewBefore':[300,540],'viewAfter':[320,568],'scrollBefore':0,'scrollAfter':100}
            row={'revision':'r2','route':'home/invite','bitmap':[320,568]};run=lambda **kw:g.action(plan,{**rec,**kw},d,row)
            run()
            for key,v in [('trusted',False),('dispatch','glow'),('dataId','row1'),('pointer',[63,145]),('clip',[0,0,40,40]),('callback','wrongAction'),('scrollAfter',0),('viewBefore',[320,568]),('endRoute','home'),('targetRevision','old'),('chronology',['pointerdown','resize-settled']),('post',{'file':'probe.png','sha256':'a'*64})]:
                with self.subTest(key=key):self.bad(lambda:run(**{key:v}))
            drag={**plan,'gesture':'drag'};r={**rec,'gesture':'drag'}
            self.bad(lambda:g.action(drag,r,d,row));r['chronology']=rec['chronology'][:3]+['pointermove']+rec['chronology'][3:];g.action(drag,r,d,row)
