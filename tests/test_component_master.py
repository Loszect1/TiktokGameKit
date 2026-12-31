"""Component lock, change-boundaries and low-token QA regressions. Browser smoke is separate."""
import copy, hashlib, json, sys, tempfile, unittest
from pathlib import Path
try:
    import jsonschema
    from PIL import Image,ImageDraw
except ImportError as exc:
    raise unittest.SkipTest("Deep QA requires Pillow + jsonschema") from exc
ROOT=Path(__file__).resolve().parents[1];SK=ROOT/"skills/ui-reskin";sys.path.insert(0,str(SK/"scripts"))
import component_guard as g
import review_sheet as sheet
import ui_review as q


class ComponentContract(unittest.TestCase):
    def setUp(self):
        self.m=q.load(SK/"assets/templates/UI_COMPONENT_MASTER.example.json")
        self.sha="1"*64;self.b=dict(schema=1,masterSha256=self.sha,game="demo",revision="r1",overrides={})
        self.old=g.derive(self.m,self.b,self.sha)
    def candidate(self,over):
        return g.derive(self.m,{**self.b,"revision":"r2","overrides":over},self.sha)
    def must_fail(self,fn):
        with self.assertRaises((ValueError,KeyError)):fn()
    def test_mixed_art_never_mutates_master(self):
        orig=copy.deepcopy(self.m)
        over={"/components/booster/art/fill":"#fac500","/components/booster/art/style":"carved","/components/progressBar/art/style":"glass"}
        a=self.candidate(over);self.assertEqual(self.m,orig);self.assertEqual(a["booster"]["geo"],self.old["booster"]["geo"]);self.assertNotEqual(a["booster"]["art"]["style"],a["progressBar"]["art"]["style"])
    def test_color_only_extra_stroke_blocked(self):
        key="/components/booster/art/fill";a=self.candidate({key:"#ff1133","/components/booster/geo/stroke":3})
        self.must_fail(lambda:g.changes(self.old,a,{"allow":{key:{"from":"#168fcf","to":"#ff1133"}}}))
    def test_wildcard_cannot_edit_master(self):
        self.must_fail(lambda:self.candidate({"/components/booster/geo/*":4}))
    def test_contract_not_from_other_version(self):
        self.must_fail(lambda:g.derive(self.m,self.b,"2"*64))
    def test_circle_cannot_be_stretched(self):
        self.must_fail(lambda:self.candidate({"/components/booster/geo/width":155}))
    def test_reference_must_be_positive(self):
        m=copy.deepcopy(self.m);m["system"]["reference"]=[0,1080]
        self.must_fail(lambda:g.validate(m))
    def test_radius_cannot_exceed_caps(self):
        self.must_fail(lambda:self.candidate({"/components/progressBar/geo/radius":23}))
    def test_caps_cannot_consume_center(self):
        self.must_fail(lambda:self.candidate({"/components/progressBar/geo/insets":[22,42,22,42]}))
    def test_explicit_height_variant_preserves_original(self):
        k="/components/progressBar/geo/height";a=self.candidate({k:96})
        req={"revision":"r2","source":"artist/42","geometryVariant":{"source":"artist/42","id":"bar.tall","revision":"r2"},"allow":{k:{"from":84,"to":96}}}
        self.assertEqual(g.changes(self.old,a,req)[0],{"progressBar"})
        self.assertEqual(self.old["progressBar"]["geo"]["insets"],a["progressBar"]["geo"]["insets"]);self.assertEqual(self.m["components"]["progressBar"]["geo"]["height"],84)
    def test_geometry_exception_not_implicit(self):
        k="/components/progressBar/geo/height";a=self.candidate({k:96});req={"revision":"r2","source":"artist/42","allow":{k:{"from":84,"to":96}}}
        self.must_fail(lambda:g.changes(self.old,a,req))
    def test_runtime_roles_from_all_real_states(self):
        self.must_fail(lambda:g.case_roles({"states":{"gameplay":{},"gameplay.settings":{}},"componentInstances":{"gameplay":{"my":"booster"}}},{},self.old))
    def test_face_mask_alpha_not_just_png_size(self):
        a=Image.new("L",(32,32));b=Image.new("L",(32,32))
        ImageDraw.Draw(a).ellipse([0,0,31,31],fill=255);ImageDraw.Draw(b).ellipse([2,0,31,31],fill=255)
        self.must_fail(lambda:g.mask_compare(a,b,(2,2,2,2),False,"face"))
    def test_resize_cannot_stretch_corner(self):
        a=Image.new("L",(14,12),0);b=Image.new("L",(14,16),0);a.putpixel((1,1),255);b.putpixel((1,2),255)
        self.must_fail(lambda:g.mask_compare(a,b,(3,3,3,3),True,"frame"))
    def test_label_may_not_touch_safe_boundary(self):
        self.must_fail(lambda:g.rect_contained([3,7,100,20],[10,4,100,100],"label"))
    def test_sheet_shows_only_flagged_or_fresh(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);p=root/"shot.png";Image.new("RGB",(32,24),"blue").save(p);r={"image":"shot.png","imageSha256":q.hashfile(p),"bitmap":[32,24]}
            l={"status":"EVIDENCE_VERIFIED","entries":{k:{"source":s,"receipt":r} for k,s in (("A","fresh"),("B","reused"),("C","reused"))}}
            o=sheet.make(l,root,root/"delta.png",["B"],1);self.assertEqual((o["shown"],o["remaining"],o["gallery"],o["errors"]),(["B"],1,3,0))
            self.must_fail(lambda:sheet.make(l,root,root/"delta.png",[],3))
    def test_no_delta_no_sheet_needed(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"no.png";o=sheet.make({"status":"EVIDENCE_VERIFIED","entries":{"A":{"source":"reused"}}},Path(t),p)
            self.assertFalse(o["shown"]);self.assertFalse(p.exists())

class ReviewRules(unittest.TestCase):
    def test_master_or_instance_binding_invalidates_correct_scope(self):
        from test_ui_delta import maps
        m,i=maps(2);m["componentInstances"]={s:{"slot":"button"} for s in m["states"]}
        m["componentMaster"]={"id":"master","version":"1.0.0","sha256":"a"*64}
        t,g0=q.cases(m,i)
        m["componentInstances"]["home"]={"slot":"newVariant"}
        u,g1=q.cases(m,i);self.assertEqual(g0,g1)
        self.assertNotEqual(t["home@small"]["fingerprint"],u["home@small"]["fingerprint"])
        self.assertEqual(t["play@small"]["fingerprint"],u["play@small"]["fingerprint"])
        m["componentMaster"]["sha256"]="b"*64
        self.assertNotEqual(g1,q.cases(m,i)[1])

    def test_missing_inner_fill_pixel_blocks_even_when_width_correct(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);dims=(50,8)
            def put(img,name):
                f=root/name;img.save(f);return {"file":name,"sha256":q.hashfile(f)}
            clip=put(Image.new("L",dims,255),"clip.png");probes={}
            for n in (0,1,50,99,100):
                w=0 if n==0 else 50 if n==100 else min(49,max(1,round(50*n/100)))
                im=Image.new("L",dims);im.paste(255,(0,0,w,8))
                if n==50:im.putpixel((4,2),0)
                probes[str(n)]={"observedFraction":n/100,"direction":"ltr","parentShot":"s","clip":clip,"fillAndTicks":put(im,str(n)+".png")}
            with self.assertRaisesRegex(ValueError,"internal gap"):g.loading_probes("bar",{"progress":probes},root,{"imageSha256":"s"},[0,0,*dims])

if __name__=="__main__":unittest.main()
