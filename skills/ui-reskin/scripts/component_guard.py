"""Read-only gate for a versioned UI Component Master. Run after ui_review verify.
Python 3.10+, Pillow, jsonschema. No approval is implied by a technical report.
All measurements/part masks must come from the settled target renderer, not the contract.
"""
import argparse
import copy
import json
import math
import re
import sys
from pathlib import Path

import ui_review as q
import layout_guard as lay

need, canon = q.need, q.canon
ROOT = Path(__file__).resolve().parents[1]
EPS = 0.5  # physical pixel only: raster/layout rounding; design values and binary masks are exact
SEQ = (list, tuple)
POINTER = re.compile(r"/components/([A-Za-z][A-Za-z0-9_.-]*)/(art|geo|type)/([A-Za-z][A-Za-z0-9]*)\Z")
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.-]*\Z")


def same(a, b):
    return canon(a) == canon(b)


def dic(v, label):
    need(isinstance(v, dict), label + " must be an object")
    return v


def word(s, label):
    need(isinstance(s, str) and s.strip(), label + " is missing")


def finite(v):
    return type(v) in (int, float) and math.isfinite(v)


def v4(v, label):
    need(isinstance(v, SEQ) and len(v) == 4 and all(finite(x) for x in v), label + ": expected x,y,width,height")
    need(v[2] >= 0 and v[3] >= 0, label + ": negative bounds")
    return v


def approx(a, b, label, eps=EPS):
    if isinstance(a, SEQ) and isinstance(b, SEQ):
        need(len(a) == len(b), label + ": vector size differs")
        for x, y in zip(a, b):
            approx(x, y, label, eps)
    else:
        need(finite(a) and finite(b) and abs(a-b) <= eps+1e-8, label + ": measured value differs")


def rect_contained(inner, outer, label):
    x,y,w,h = v4(inner,label); a,b,c,d = v4(outer,label)
    need(x >= a-EPS and y >= b-EPS and x+w <= a+c+EPS and y+h <= b+d+EPS, label + ": outside bounds")


def derive(master, snap, master_hash):
    need(snap.get("schema") == 1 and snap.get("masterSha256") == master_hash, "project not pinned to this Master")
    for k in ("game","revision"):
        word(snap.get(k), k)
    result = copy.deepcopy(master)
    for path,value in dic(snap["overrides"], "overrides").items():
        m = POINTER.fullmatch(path)
        need(m, "no subtree, wildcard, system or identity overrides: "+path)
        cid,group,key = m.groups()
        need(key!="slotAnchors","nested slot anchor-map change requires a new explicitly approved Master variant")
        need(cid in result["components"] and key in result["components"][cid].get(group,{}), "unknown Master field: "+path)
        result["components"][cid][group][key] = value
    validate(result)
    return result["components"]


def validate(master):
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise ValueError("jsonschema is needed to verify the component contract") from exc
    schema = q.load(ROOT/"assets/templates/component-master.schema.json")
    err = next(Draft202012Validator(schema).iter_errors(master), None)
    if err:
        raise ValueError("component schema: "+"/".join(str(p) for p in err.absolute_path)+": "+err.message)
    for cid,c in master["components"].items():
        g=c["geo"];w,h=g["width"],g["height"];l,t,r,b=g["insets"];rad=g["radius"];stroke=g["stroke"];bevel=g["bevel"]
        need(all(0 <= n <= 1 for n in g["pivot"]), cid+": invalid pivot")
        need(2*rad <= min(w,h) and stroke*2 <= min(w,h) and bevel < h,cid+": impossible silhouette/stroke/bevel")
        for side in ("padding","inkInsets"):
            a,j,k,e=g[side];need(a+k<w and j+e<h,cid+": "+side+" consumes face")
        if g["shape"] in ("circle","capsule"):
            need(2*rad == min(w,h),cid+": invalid circle/pill radius")
        if g["shape"] == "circle":
            need(w == h and g["sizePolicy"]=="fixed",cid+": circle cannot be stretched")
        if g["renderMode"] == "sliced":
            need(l+r<w and t+b<h and min(l,t,r,b)>=max(rad,stroke,bevel),cid+": unsafe 9-slice caps")
        else:
            need(not any((l,t,r,b)),cid+": non-sliced item cannot declare insets")


def changes(before, after, req):
    actual={}
    for cid,c in before.items():
        for group in ("geo","art","type"):
            for k,v in c.get(group,{}).items():
                dest=after[cid][group][k]
                if not same(v,dest):
                    actual[f"/components/{cid}/{group}/{k}"]={"from":v,"to":dest}
    need(actual and same(actual, dic(req["allow"],"allow")), "effective changes differ from the exact property allowlist")
    geo=any(not "/art/" in k for k in actual)
    variant=req.get("geometryVariant")
    if geo:
        need(isinstance(variant,dict) and variant.get("source")==req["source"],"geometry/type change requires a separately cited explicit exception")
        word(variant.get("id"),"project variant ID")
        need(variant.get("revision")==req["revision"],"wrong variant revision")
    else:
        need(variant is None,"color/art edit cannot authorize geometry")
    return {k.split("/")[2] for k in actual}, actual


def load_side(root,spec,verified=None):
    j=lambda k:q.load(q.checked_file(root,spec[k]))
    evidence=(root/spec["evidenceRoot"]).resolve()
    need(evidence.is_relative_to(root.resolve()) and evidence.is_dir(),"evidence directory outside run")
    mapping,index,ledger=j("map"),j("index"),verified if verified is not None else j("ledger")
    if "measurements" in spec:
        paint=j("measurements")
    else:
        paint=dict(format=1,game=ledger["game"],revision=ledger["revision"],cases={},layout={})
        for k,entry in ledger["entries"].items():
            details=entry["receipt"].get("details") or {}
            if "components" in details:paint["cases"][k]=details["components"]
            if "layout" in details:paint["layout"][k]=details["layout"]
    table,_=q.cases(mapping,index)
    need(ledger.get("schema")==1 and ledger.get("mappingComplete") is True and
         ledger.get("status")=="EVIDENCE_VERIFIED" and mapping["mappingComplete"] and not mapping["unmappedChanges"],
         "complete ledger required")
    required=set(table)
    need(set(ledger["entries"])==required,"ledger incomplete for requested stage")
    need(all(paint[k]==ledger[k]==mapping[k] for k in ("game","revision")), "side artifacts reference different game/build")
    for k, entry in ledger["entries"].items():
        need(entry["fingerprint"]==table[k]["fingerprint"], "stale QA input: "+k)
        need(entry["source"] in ("fresh","reused"), "bad receipt origin")
        fresh=entry["source"]=="fresh"
        q.proof(entry["receipt"],table[k],evidence,wanted_revision=ledger["revision"] if fresh else None,
                wanted_run=ledger["run"] if fresh else None)
    need(paint.get("format")==1,"unsupported paint observations")
    return mapping,table,ledger,paint,evidence


def safe_mask(root,desc,expected_size,threshold=128):
    from PIL import Image
    need(isinstance(desc,dict),"missing isolated renderer mask")
    file=q.checked_file(root,desc["file"]);need(q.hashfile(file)==desc["sha256"],"part-mask SHA differs")
    with Image.open(file) as img:
        need(img.format=="PNG" and img.mode in ("L","RGBA") and list(img.size)==expected_size,"wrong mask mode, crop or dimensions")
        a=img.getchannel("A") if img.mode=="RGBA" else img.copy()
        return a.point(lambda n:255 if n>=threshold else 0)


def mask_compare(a,b,insets,resized,layer):
    from PIL import Image
    if a.size==b.size:
        need(a.tobytes()==b.tobytes(),layer+": changed painted outline/occupancy")
        return
    need(resized,layer+": unapproved crop size")
    l,t,r,bot=insets
    def axes(w,h):
        need(l+r<w and t+bot<h,layer+": resized target below sum of caps")
        return ([0,l,w-r,w],[0,t,h-bot,h])
    xx,yy=axes(*a.size);XX,YY=axes(*b.size)
    for j in range(3):
        for i in range(3):
            A=a.crop((xx[i],yy[j],xx[i+1],yy[j+1]));B=b.crop((XX[i],YY[j],XX[i+1],YY[j+1]))
            if min(*A.size,*B.size)==0:continue
            # Never resize a corner; compare nine actual regions. In an elastic strip only
            # its legal axis can change. Nonmatching art is blocked rather than auto-approved.
            if i!=1 and j!=1:
                need(A.size==B.size,layer+": cap dimensions differ")
            elif i==1 and j!=1:need(A.height==B.height,layer+": horizontal edge thickness changed")
            elif j==1 and i!=1:need(A.width==B.width,layer+": vertical edge thickness changed")
            expect=A if A.size==B.size else A.resize(B.size,Image.Resampling.NEAREST)
            need(expect.tobytes()==B.tobytes(),layer+": fixed caps/edge or elastic occupancy differ")


# DU→physical px. Values originate in renderer instrumentation; a paint mask counters
# false confidence from matching configured radii, overall PNG dimensions or filenames.
def measurement(c,p,root,row,reference=(1080,1920)):
    g=c["geo"]; face=v4(p["rect"],"paint crop"); x,y,w,h=face
    dpr=row.get("devicePixelRatio",1);view=row["view"]
    scale=min(view["width"]/reference[0],view["height"]/reference[1])*dpr
    approx(p["cameraScaleXY"],[scale,scale],"non-uniform or non-Expand transform",1e-5)
    need(w>0 and h>0,"empty paint rectangle")
    policy=g["sizePolicy"]
    if isinstance(policy,dict):
        for axis,value in (("width",w),("height",h)):
            rule=policy[axis]
            need(rule.get("min",0)*scale-EPS<=value<=rule.get("max",math.inf)*scale+EPS,"responsive "+axis+" out of bounds")
            if rule["mode"]=="fixed":approx(value,rule["value"]*scale,"fixed "+axis)
    if policy in ("fixed","expand-height"):approx(w,g["width"]*scale,"paint width")
    if policy in ("fixed","expand-width"):approx(h,g["height"]*scale,"paint height")
    safe=view["safeInsets"];sl,st,sr,sb=safe
    # Safe insets in the target index use [left, top, right, bottom] logical viewport units.
    safe_rect=[sl*dpr,st*dpr,(view["width"]-sl-sr)*dpr,(view["height"]-st-sb)*dpr]
    rect_contained(face,safe_rect,"visible frame / safe area")
    approx(p["pivot"],g["pivot"],"pivot",1e-6)
    need(p["anchor"]==g["anchor"] and p["renderMode"]==g["renderMode"],"anchor or draw mode mismatch")
    for k in ("radius","stroke","bevel","gap"):
        approx(p[k],g[k]*scale,k)
    for k in ("padding","insets","inkInsets","safeMargin","opticalLabelOffset"):
        approx(p[k],[z*scale for z in g[k]],k)
    need(same(p["art"],c["art"]),"renderer art binding differs from requested component style")
    l,t,r,b=p["insets"]
    if g["renderMode"]=="sliced":
        need(l+r<w and t+b<h,"rendered control too small for locked caps")
    l,t,r,b=g["hitOutsets"]
    approx(v4(p["hitbox"],"hitbox"),[x-l*scale,y-t*scale,w+(l+r)*scale,h+(t+b)*scale],"hitbox")
    need(p["semanticState"] in c["states"],"unknown actual semantic state")
    slots=dic(p["slots"],"content bounds")
    need(set(slots)==set(g["slotAnchors"]),"visible slots do not match approved slots (use explicit state variants)")
    for key,rct in slots.items():
        rect_contained(rct,face,"content slot "+key)
    if "type" in c:need("label" in slots,"missing visible text observation; use a separate textless variant")
    if "label" in slots:
        need("type" in c,"uncontracted typography")
        ty=c["type"];text=p["text"];need(text["loadedFace"] in [ty["face"],*ty["fallbacks"]] and text["weight"]==ty["weight"],"wrong or unavailable font")
        approx(text["size"],ty["size"]*scale,"font size");approx(text["scaleXY"],[1,1],"text squeezed",1e-6)
        need(text["glyphsReady"] is True and text["overflow"] is False,"missing glyphs or overflow")
        pl,pt,pr,pb=p["padding"];rect_contained(slots["label"],[x+pl,y+pt,w-pl-pr,h-pt-pb],"label padding")
    if "icon" in slots and "label" in slots:
        a,b=slots["icon"],slots["label"]
        need(a[0]+a[2]<=b[0]+EPS or b[0]+b[2]<=a[0]+EPS or a[1]+a[3]<=b[1]+EPS or b[1]+b[3]<=a[1]+EPS,
             "text overlaps icon")
    if g["badgeSlot"]=="top-right" and "badge" in slots:
        bx,by,bw,bh=slots["badge"];need(bx+bw/2>=x+w/2 and by+bh/2<=y+h/2,"badge outside fixed top-right compartment")
    need(p["shot"]==row["imageSha256"],"measurements not tied to the target capture")
    ms=p["masks"];need(set(ms)=={"face","stroke","bevel"},"missing/extra isolated rendered part masks")
    dims=[round(w),round(h)];m={k:safe_mask(root,d,dims) for k,d in ms.items()}
    need(m["face"].getbbox() is not None and (not g["stroke"] or m["stroke"].getbbox()) and
         (not g["bevel"] or m["bevel"].getbbox()),"empty painted component layer")
    ix,iy,ir,ib=p["inkInsets"];approx(m["face"].getbbox(),[ix,iy,dims[0]-ir,dims[1]-ib],"visible ink versus image padding",1)
    return scale,m

def compare_paint(row0,row1,basepaint,newpaint,root0,root1,art_changes,layout_changes):
    """Compare actual composed pixels, not a config color. Freeze deterministic overlays first."""
    from PIL import Image, ImageChops
    if layout_changes: return  # explicit size/layout: 9-region / metric proof + Gallery inspection instead
    def crop(row, paint, root):
        x,y,w,h=[round(v) for v in paint["rect"]]
        with Image.open(q.checked_file(root,row["image"])) as im:return im.convert("RGB").crop((x,y,x+w,y+h))
    A=crop(row0,basepaint,root0);B=crop(row1,newpaint,root1)
    need(A.size==B.size,"pair of composed instance crops differs")
    dims=list(A.size);frommask=lambda k:safe_mask(root0,basepaint["masks"][k],dims,255)
    if not art_changes:protect=frommask("face")
    else:
        protect=Image.new("L",A.size,0)
        if not (art_changes & {"outline","style","texture","icon"}):protect=ImageChops.lighter(protect,frommask("stroke"))
        if not (art_changes & {"bevelLight","bevelShadow","style","texture","icon"}):
            protect=ImageChops.lighter(protect,frommask("bevel"))
        if art_changes <= {"outline","bevelLight","bevelShadow"}:
            inner=frommask("face")
            for name in ("stroke","bevel"):inner=ImageChops.subtract(inner,safe_mask(root0,basepaint["masks"][name],dims,1))
            protect=ImageChops.lighter(protect,inner)
    diff=ImageChops.difference(A,B);bands=diff.split()
    changed=ImageChops.lighter(bands[0],ImageChops.lighter(bands[1],bands[2]))
    need(not ImageChops.multiply(changed,protect).getbbox(),"composed pixels changed inside a protected material/peer")


def loading_probes(case, paint, root, row, face):
    # Each fraction is exercised on the real progress setter; a projected target-viewport
    # mask of BOTH fill and decorative stripes is compared with the actual inner clip.
    from PIL import ImageChops, Image
    probes=paint["progress"];need(set(probes)=={"0","1","50","99","100"},case+": missing actual progress endpoints")
    prev=0
    for key in ("0","1","50","99","100"):
        v=probes[key];approx(v["observedFraction"],int(key)/100,"rendered progress",1e-7)
        need(v.get("parentShot")==row["imageSha256"],"probe does not belong to case")
        dims=[round(face[2]),round(face[3])]
        inner=safe_mask(root,v["clip"],dims);bar=safe_mask(root,v["fillAndTicks"],dims)
        box=inner.getbbox();need(box is not None,"empty track clip")
        need(not ImageChops.subtract(bar,inner).getbbox(),"fill/ticks protrude past real inner clipping")
        n=bar.histogram()[255];total=inner.histogram()[255];need(n>=prev,"fill moves backwards");prev=n
        if key=="0":need(n==0,"empty track still painted")
        if key=="100":need(n==total,"full track leaves gap/seam")
        if key in ("1","50","99"):need(0<n<total,"intermediate fill is empty or full")
        # A clipping *mask* means geometric occupancy, not RGB pattern gaps.
        ink=bar.getbbox()
        if ink:
            if v["direction"]=="ltr": edge=ink[2]-box[0]
            elif v["direction"]=="rtl": edge=box[2]-ink[0]
            else:raise ValueError("progress direction must be ltr/rtl")
            approx(edge,(box[2]-box[0])*int(key)/100,"actual progress width",1.25)
        direction=v["direction"];need(direction in {"ltr","rtl"},"unknown fill direction")
        width=box[2]-box[0];cut=width*int(key)/100
        start,end=(box[0],box[0]+max(0,math.floor(cut)-1)) if direction=="ltr" else (box[2]-max(0,math.floor(cut)-1),box[2])
        if end>start:
            zone=(start,box[1],end,box[3])
            need(not ImageChops.subtract(inner.crop(zone),bar.crop(zone)).getbbox(),"internal gap in progress fill")


def case_roles(m,table,components):
    # Independent runtime route index enumerates states. Project binding lists every on-screen
    # instance per state, including HUD behind overlays; use real visible instance IDs.
    binds=dic(m.get("componentInstances"),"missing source/scene componentInstances inventory")
    need(set(binds)==set(m["states"]),"component instance inventory must cover every player state")
    out={}
    for case,req in table.items():
        roles=dic(binds[req["state"]],case)
        for key,cid in roles.items():
            need(TOKEN.fullmatch(key) and cid in components,case+": invalid instance/component binding")
        out[case]=roles
    return out


def exact_keys(obj,keys,why):
    need(set(dic(obj,why))==set(keys),why)


def compare(root, cfg, next_side=None):
    j=lambda k:q.load(q.checked_file(root,cfg[k]))
    master,jb,ja,req=(j(k) for k in ("master","before","after","request"))
    sha=q.hashfile(q.checked_file(root,cfg["master"]))
    need(req.get("schema")==1 and req["masterSha256"]==sha and req["baselineSha256"]==q.hashfile(q.checked_file(root,cfg["before"])),"unapproved Master/baseline bytes")
    need(jb["game"]==ja["game"]==req["game"] and jb["revision"]==req["baseRevision"] and ja["revision"]==req["revision"] and req["revision"]!=req["baseRevision"],"project/revision drift")
    word(req["source"],"change request provenance")
    validate(master);bc=derive(master,jb,sha);ac=derive(master,ja,sha)
    touched,paths=changes(bc,ac,req)
    m0,t0,l0,p0,e0=load_side(root,cfg["prior"]);m1,t1,l1,p1,e1=next_side or load_side(root,cfg["next"])
    need(l0.get("guard")=="VERIFIED" and l0.get("qualityHash")==q.sig({k:v for k,v in l0.items() if k!="qualityHash"}), "prior geometry not verified")
    need(m0["game"]==m1["game"]==req["game"] and m0["revision"]==jb["revision"] and m1["revision"]==ja["revision"],"wrong target builds")
    master_binding={"id":master["id"],"version":master["version"],"sha256":sha}
    need(m0.get("componentMaster")==m1.get("componentMaster")==master_binding,"delta maps do not reference pinned Master")
    # Old immutable Master files stay byte-compatible. New layout standards require an
    # independently sourced contract pinned inside the approved Master, never a caller opt-out.
    contract=None; rel_cases=rel_rules=rel_actions=0
    if "layoutContractSha256" in master:
        lp=q.checked_file(root,cfg["layoutContract"])
        need(q.hashfile(lp)==master["layoutContractSha256"],"wrong layout-family contract pin")
        contract=q.load(lp)
        lay.validate(contract,m0["states"]);lay.validate(contract,m1["states"])
    else:
        need("layoutContract" not in cfg,"untrusted layout contract: pin it in the approved Master")
    need(m0.get("designSize",master["system"]["reference"])==m1.get("designSize",master["system"]["reference"])==master["system"]["reference"], "reference size drift")
    for data,components in [(m0,bc),(m1,ac)]:
        for state,ids in data["componentInstances"].items():
            if "componentSignature" in data["states"][state]:
                need(data["states"][state]["componentSignature"]==q.sig({cid:components[cid] for cid in set(ids.values())}), "stale component snapshot")
    roles0=case_roles(m0,t0,bc);roles1=case_roles(m1,t1,ac)
    need(l1.get("event")=="edit","use edit for comparing target revisions")
    need(same(roles0,roles1),"runtime inventory/instance geometry changed: explicitly reconcile revision and review instead")
    allcases={k for k,v in roles1.items() if set(v.values())&touched}
    for cid in touched:need(any(cid in v.values() for v in roles1.values()),cid+": changed component not in any real screen")
    active=sorted(allcases | {k for k,e in l1["entries"].items() if e["source"]=="fresh"})
    need(active,"no cases for change")
    fingerprint=q.sig({"master":sha,"game":req["game"],"before":req["baselineSha256"],"after":ac,"change":req})
    manual_review=[];n=0
    for k in active:
        a,b=t0[k],t1[k]
        for field in ("state","route","view","expect"):
            need(same(a[field],b[field]),k+": compare only same state, expectation, route and viewport")
        r0=l0["entries"][k]["receipt"];r1=l1["entries"][k]["receipt"]
        need(l1["entries"][k]["source"]=="fresh",k+": changed state needs a fresh capture")
        need(r0.get("devicePixelRatio",1)==r1.get("devicePixelRatio",1) and r0["bitmap"]==r1["bitmap"],"compare only same physical viewport")
        if contract:
            family=contract["states"][b["state"]]
            if isinstance(family,str):
                for painted,line,ev in ((p0,r0,e0),(p1,r1,e1)):
                    observation=painted["layout"][k]
                    nr,na=lay.observe(contract["families"][family],observation,line,ev,master["system"]["reference"])
                rel_cases+=1;rel_rules+=nr;rel_actions+=na
        x0=p0["cases"][k];x1=p1["cases"][k]
        auto=m1["states"][b["state"]].get("autoLayout")
        need(same(auto,m0["states"][a["state"]].get("autoLayout")), "layout rules changed: require explicit layout baseline")
        if auto:
            lay.auto_layout(auto,r0,bc,x0,master["system"]["reference"])
            lay.auto_layout(auto,r1,ac,x1,master["system"]["reference"])
        exact_keys(x0,roles0[k],k+": baseline measurements do not cover every visible instance")
        exact_keys(x1,roles1[k],k+": candidate measurements do not cover every visible instance")

        for iid,cid in sorted(roles1[k].items()):
            be,af=x0[iid],x1[iid];c0,c1=bc[cid],ac[cid];g0,g1=c0["geo"],c1["geo"]
            need(be["component"]==af["component"]==cid and be["semanticState"]==af["semanticState"],"wrong component/actual semantic state")
            state_key="componentState:"+iid
            need(a["expect"].get(state_key)==b["expect"].get(state_key)==be["semanticState"],"component semantic state not independently asserted by route/receipt")
            s,masks0=measurement(c0,be,e0,r0,master["system"]["reference"]);_,masks1=measurement(c1,af,e1,r1,master["system"]["reference"])
            need(be.get("locale") and be["locale"]==af.get("locale"),"different/missing locale")
            # Responsiveness may expand a family on another viewport, not between paired cases.
            W=g1["width"]-g0["width"];H=g1["height"]-g0["height"]
            dynamic=auto and isinstance(g1["sizePolicy"],dict)
            need(auto or not isinstance(g1["sizePolicy"],dict),"axis policies require a layout tree")
            if dynamic:
                W,H=[(af["rect"][i]-be["rect"][i])/s for i in (2,3)]
            approx(af["rect"][2]-be["rect"][2],W*s,"unauthorized width delta",1.01)
            approx(af["rect"][3]-be["rect"][3],H*s,"unauthorized height delta",1.01)
            for axis,delta in ((0,W),(1,H)):
                same_pivot=(g0["pivot"]==g1["pivot"] and g0["anchor"]==g1["anchor"])
                if same_pivot and not auto:approx(af["rect"][axis]-be["rect"][axis],-delta*s*g1["pivot"][axis],"unauthorized anchor movement",1.01)
            visual_keys={i.split("/")[-1] for i in paths if i.startswith("/components/"+cid+"/geo/")}
            reshaped=bool(visual_keys & {"shape","radius","insets","stroke","bevel","inkInsets","renderMode"})
            resized=bool(W or H)
            need(set(be["slots"])==set(af["slots"]),"unapproved slot addition/removal")
            moved_slots=bool(visual_keys & {"padding","alignment","layout","gap","slotAnchors","opticalLabelOffset","badgeSlot"})
            if not moved_slots and not any(i.startswith("/components/"+cid+"/type/") for i in paths):
                for slot,p0rect in be["slots"].items():
                    p1rect=af["slots"][slot];approx(p0rect[2:],p1rect[2:],"painted slot changed size: "+slot)
                    for axis in (0,1):
                        origin_dx=af["rect"][axis]-be["rect"][axis]
                        extent_dx=af["rect"][axis+2]-be["rect"][axis+2]
                        approx(p1rect[axis]-p0rect[axis],origin_dx+extent_dx*g1["slotAnchors"][slot][axis],"painted slot moved: "+slot,1.01)
            manual=reshaped or (resized and g1["renderMode"]!="sliced")
            if manual:manual_review.append([k,iid])
            else:
                ins=[round(z*s) for z in g1["insets"]]
                for layer in ("face","stroke","bevel"):mask_compare(masks0[layer],masks1[layer],ins,resized,layer)
            art_keys={k.split("/")[-1] for k in paths if k.startswith("/components/"+cid+"/art/")}
            type_changed=any(k.startswith("/components/"+cid+"/type/") for k in paths)
            compare_paint(r0,r1,be,af,e0,e1,art_keys,visual_keys or type_changed)
            if c1["family"].endswith(".progress"):
                loading_probes(k,be,e0,r0,be["rect"]);loading_probes(k,af,e1,r1,af["rect"])
            n+=1
    return {"status":"PATCH_QA_VERIFIED","game":req["game"],"revision":req["revision"],
            "master":master["id"]+"@"+master["version"],"patch":fingerprint,"inspectInGallery":manual_review,
            "casesChecked":len(active),"instancesChecked":n,"galleryFresh":l1["fresh"],"galleryReused":l1["reused"],"errors":0,
            "mode":l1["mode"],"artistFinalApproval":False,
            "layoutSystem":{"status":("MEASURED" if rel_cases else "NO_APPLICABLE_CASE") if contract else "LEGACY_NOT_MEASURED",
                            "cases":rel_cases,"rules":rel_rules,"actions":rel_actions}}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("run",type=Path);args=parser.parse_args(argv)
    try:
        result=compare(args.run.resolve().parent,q.load(args.run))
    except (KeyError,ValueError,TypeError,AttributeError,ImportError,IndexError,OSError) as e:
        print(json.dumps({"status":"BLOCKED","errors":1,"firstError":str(e)},ensure_ascii=False));return 2
    print(json.dumps(result,ensure_ascii=False));return 0


if __name__=="__main__":sys.exit(main())
