"""Deterministic, isolated regression scenarios; no browser or network needed."""
import copy, hashlib, json, struct, sys, tempfile, unittest, zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/ui-reskin/scripts'))
import ui_review as q
import snapshot_inputs as inputs

def token(k):return hashlib.sha256(k.encode()).hexdigest()
def maps(views=1):
    vs={'small':{'width':320,'height':568,'safeInsets':[0,0,0,0]},'tall':{'width':390,'height':844,'safeInsets':[0,0,0,0]}}
    names=['home','play','settings']
    index=dict(schema=1,game='delta-fixture',revision='R1',views=vs,states={s:list(vs)[:views] for s in names})
    units={k:{'impact':'global-font' if k=='font' else 'local','sha256':token(k),'uses':deps} for k,deps in [('font',[]),('home',['font']),('hud',['font']),('popup',['hud'])]}
    m=dict(schema=1,game=index['game'],revision=index['revision'],mappingComplete=True,unmappedChanges=[],units=units,states={})
    for state,unit,route,screen,action,after in [('home','home','start','Home','enter','Gameplay'),('play','hud','start/play','Gameplay','settings','Settings'),('settings','popup','start/play/settings','Settings','close','Gameplay')]:
        m['states'][state]={'uses':[unit],'route':route,'fixture':{},'expect':{'screen':screen,'action:'+action:after},'actions':[action],'checks':{'layoutOverflowPx':{'max':0},'bodyPaddingPx':{'min':8}}}
    return m,index
def PNG(w,h):
    def part(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+part(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+part(b'IDAT',zlib.compress((b'\x00'+(b'\x00\x33\xcc'*w))*h))+part(b'IEND',b'')
class TestUIIteration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.m,self.i=maps()
        self.p,self.t,self.g=q.make_plan(self.m,self.i,None,self.root,'baseline','zero')
        self.e={}
        for k,r in self.t.items():
            w,h=r['view']['width'],r['view']['height'];name=k.replace('@','-')+'.png'
            (self.root/name).write_bytes(PNG(w,h))
            self.e[k]={**{n:r[n] for n in ('route','state','viewport','view')},'origin':'target-runtime','revision':'R1','run':'zero','observed':r['expect'].copy(),'metrics':{'layoutOverflowPx':0,'bodyPaddingPx':20},'runtimeErrors':[],'bitmap':[w,h],'image':name,'imageSha256':q.hashfile(self.root/name)}
        self.old=q.verify(self.m,self.i,None,self.e,self.root,'baseline','zero')
    def plan(self,what='edit'):return q.make_plan(self.m,self.i,self.old,self.root,what,'next')[0]
    def test_no_change_reuses_all_not_approval(self):
        self.i['revision']=self.m['revision']='R2';self.assertEqual(len(self.plan()['reuse']),3)
        l=q.verify(self.m,self.i,self.old,{},self.root,'edit','next');self.assertFalse(l['artistApproved']);self.assertEqual(l['entries']['play@small']['receipt']['revision'],'R1')
    def test_transitive_hud_in_overlay(self):
        self.m['units']['hud']['sha256']=token('new');self.assertEqual(set(self.plan()['capture']),{'settings@small','play@small'})
    def test_global_impact_and_milestone_and_export_full(self):
        for impact in q.GLOBAL:
            with self.subTest(impact=impact):
                self.m['units']['hud']['impact']=impact;self.assertEqual(len(self.plan()['capture']),3)
        self.m['units']['hud']['impact']='local'
        for what in ['baseline','milestone','export']:self.assertEqual(len(self.plan(what)['capture']),3)
    def test_missing_and_corrupted_artifacts_or_wrong_screen_recapture(self):
        (self.root/'home-small.png').unlink();(self.root/'play-small.png').write_bytes(b'bad');self.old['entries']['settings@small']['receipt']['observed']['screen']='Home'
        self.assertEqual(len(self.plan()['capture']),3)
    def test_wrong_callback_and_runtime_error_block(self):
        r=self.e['settings@small']
        for key,val in [('observed',{'screen':'Settings','action:close':'Home'}),('runtimeErrors',['failed']),('metrics',{'layoutOverflowPx':4,'bodyPaddingPx':20}),('run','earlier'),('revision','older'),('image','../escaped.png'),('devicePixelRatio',2)]:
            with self.subTest(key=key):
                e=copy.deepcopy(self.e);e['settings@small'][key]=val
                with self.assertRaises(ValueError):q.verify(self.m,self.i,None,e,self.root,'baseline','zero')
    def test_independent_index_and_retired_mandatory(self):
        del self.m['states']['settings']
        with self.assertRaises(ValueError):self.plan()
        del self.i['states']['settings']
        with self.assertRaises(ValueError):self.plan()
        self.m['retiredCaptures']={'settings@small':'removed from player UI, verified old route and caller'};self.assertEqual(self.plan()['retired'],['settings@small'])
    def test_unknown_settings_and_old_cache_safe(self):
        self.m['unmappedChanges']=['unclassified'];self.assertEqual(self.plan()['mode'],'full');self.m['unmappedChanges']=[]
        self.old.pop('status');self.assertEqual(self.plan()['mode'],'full')
    def test_changed_view_and_extra_receipt(self):
        self.i['states']['settings'].append('tall');self.assertEqual(set(self.plan()['capture']),{'settings@tall'})
        with self.assertRaises(ValueError):q.verify(self.m,self.i,self.old,self.e,self.root,'edit','next')
    def test_unobserved_actions_are_rejected(self):
        del self.m['states']['home']['expect']['action:enter']
        with self.assertRaises(ValueError):self.plan()
    def test_graph_cycles_and_cross_game_block(self):
        self.m['units']['hud']['uses']=['popup']
        with self.assertRaises(ValueError):self.plan()
        self.m['units']['hud']['uses']=['font'];self.i['game']='different'
        with self.assertRaises(ValueError):self.plan()
    def test_source_binding_hashes_local_bytes_and_flags_unowned(self):
        d=self.root/'src';d.mkdir()
        for name in self.m['units']:(d/(name+'.css')).write_text(name)
        bind={'schema':1,'game':self.m['game'],'include':['src'],'files':{n:['src/'+n+'.css'] for n in self.m['units']}}
        a,s=inputs.snap(self.root,bind,copy.deepcopy(self.m));self.assertFalse(a['unmappedChanges'])
        (d/'hud.css').write_text('changed');(d/'missed.txt').write_text('new')
        b,_=inputs.snap(self.root,bind,copy.deepcopy(self.m),s)
        self.assertNotEqual(a['units']['hud']['sha256'],b['units']['hud']['sha256']);self.assertEqual(b['unmappedChanges'],['src/missed.txt'])
    def test_real_equal_size_pixel_comparison(self):
        try:from PIL import Image
        except ImportError:self.skipTest('optional Pillow')
        before=self.root/'home-small.png';im=Image.open(before).convert('RGBA');im.putpixel((10,7),(19,0,0,221));out=self.root/'b.png';im.save(out)
        result=q.diff_images(before,out);self.assertEqual((result['pixelsChanged'],result['bounds']),(1,(10,7,11,8)));self.assertFalse(result['artistApproved'])
if __name__=='__main__':unittest.main()
