"""End-to-end component gate against the included rendered browser fixture only.
Requires real Chromium, Node Playwright, Pillow and jsonschema. Never mutates a game.
"""
import argparse,copy,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1];SK=R/"skills/ui-reskin";sys.path.insert(0,str(SK/"scripts"))
import ui_review as q
import component_guard as cg
import quality_gate as gate


def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");return p


def run(d,browser,auto=False):
    layout={"id":"hud","mode":"column","align":"center","justify":"center","gap":28,
            "children":[{"id":k,"component":k} for k in ("progressBar","booster")]} if auto else None
    base=q.load(SK/"assets/templates/UI_COMPONENT_MASTER.example.json");base["id"]="smoke-only";base["components"]["progressBar"]["type"]["face"]="Arial"
    master=save(d/"master.json",base);sha=q.hashfile(master)
    def make(side,rev,overrides,previous=None,wrong=None):
        s=d/side;s.mkdir(); ev=s/"evidence";snap=dict(schema=1,game="gamekit-smoke",revision=rev,masterSha256=sha,overrides=overrides)
        sp=save(s/"snapshot.json",snap);comps=cg.derive(base,snap,sha)
        conf=save(s/"fixture.json",dict(components=comps,revision=rev,layout=layout));cmd=["node",str(R/"tests/fixtures/ui-master/capture.cjs"),str(conf),str(ev),wrong or ""]
        cp=subprocess.run(cmd,env=dict(os.environ,GAMEKIT_CHROME=browser),capture_output=True,text=True,timeout=60)
        if cp.returncode:raise RuntimeError(cp.stderr)
        rt=q.load(ev/"runtime.json");st="gameplay"
        m=dict(schema=1,game="gamekit-smoke",revision=rev,mappingComplete=True,unmappedChanges=[],
               units={"hud":{"uses":[],"impact":"local","sha256":q.hashfile(conf)}},
               componentMaster={"id":base["id"],"version":base["version"],"sha256":sha},
               componentInstances={st:{"booster":"booster","progressBar":"progressBar"}},
               states={st:{"route":"home/play","uses":["hud"],"expect":{"screen":st,"componentState:booster":"enabled","componentState:progressBar":"progress"},"checks":{"visibleComponentCount":{"min":2,"max":2}},"fixture":{"seed":1},"actions":[]}})
        if layout:m["states"][st]["autoLayout"]={"spec":layout}
        idx=dict(schema=1,game=m["game"],revision=rev,views={k:v["view"] for k,v in rt.items()},states={st:list(rt)})
        table,_=q.cases(m,idx);paint=dict(format=1,game=m["game"],revision=rev,cases={});rows={}
        for view,item in rt.items():
            key=st+"@"+view;shot=item["shot"];vp=item["view"]
            rows[key]=dict(origin="target-runtime",game=item["game"],revision=item["revision"],run=rev,state=item["screen"],viewport=view,route=item["route"],view=vp,
                observed={"screen":item["screen"],**{"componentState:"+k:r["semanticState"] for k,r in item["records"].items()}},metrics={"visibleComponentCount":len(item["records"])},runtimeErrors=item["errs"],image=shot["file"],imageSha256=shot["sha256"],bitmap=[vp["width"],vp["height"]],devicePixelRatio=1)
            paint["cases"][key]=item["records"]
        ledger=q.verify(m,idx,previous,rows,ev,"edit" if previous else "baseline",rev)
        for k,obj in (("map",m),("index",idx),("ledger",ledger),("paint",paint)):save(s/(k+".json"),obj)
        sidecfg={k:side+"/"+k+".json" for k in ("map","index","ledger")};sidecfg.update(evidenceRoot=side+"/evidence",measurements=side+"/paint.json")
        return sidecfg,ledger,sp
    g0,l0,s0=make("before","R1",{})
    initial=gate.audit(d,{"master":"master.json","after":"before/snapshot.json","next":g0})
    assert initial["instances"]==4 and initial["tier"]=="deep"
    def cli(config,run,prior=False):
        cfg=save(d/(run+"-gate.json"),config)
        side=config["next"]
        ledger=q.load(d/side["ledger"])
        receipts=save(d/(run+"-fresh.json"),{k:v["receipt"] for k,v in ledger["entries"].items()})
        # Use new ledgers only. The raw fixture evidence remains available.
        side["ledger"]=run+"-verified.json"
        save(cfg,config)
        cmd=[sys.executable,str(SK/"scripts/ui_review.py"),"verify","--map",str(d/side["map"]),
             "--index",str(d/side["index"]),"--run",run,"--event",ledger["event"],"--receipts",str(receipts),
             "--out",str(d/side["ledger"]),"--evidence-root",str(d/side["evidenceRoot"]),"--gate",str(cfg)]
        if prior:cmd.extend(["--previous",str(d/config["prior"]["ledger"])])
        result=subprocess.run(cmd,text=True,capture_output=True,timeout=45)
        if result.returncode:raise ValueError(result.stderr)
        checked=q.load(d/side["ledger"])
        assert checked["guard"]=="VERIFIED" and checked["quality"]["tier"]=="deep"
        return checked
    l0=cli({"master":"master.json","after":"before/snapshot.json","next":g0},"R1")
    def patch(name,over,wrong=None):
        g1,l1,s1=make(name,name,over,l0,wrong);req=dict(schema=1,game="gamekit-smoke",baseRevision="R1",revision=name,masterSha256=sha,baselineSha256=q.hashfile(s0),source="test-fixture/change",allow={},geometryVariant=None)
        for p,v in over.items():
            _,_,cid,group,k=p.split("/");req["allow"][p]={"from":base["components"][cid][group][k],"to":v}
            if group!="art":req["geometryVariant"]=dict(source=req["source"],id="fixture-height",revision=name)
        save(d/name/"request.json",req)
        c={"master":"master.json","before":"before/snapshot.json","after":name+"/snapshot.json","request":name+"/request.json","prior":g0,"next":g1}
        cfg=save(d/name.join(("run-",".json")),c)
        if wrong:
            try:cg.compare(d,c);raise AssertionError("expected block on rendered-only defect")
            except ValueError as e:
                expected="painted outline" if wrong=="thin-outline" else "protected material/peer"
                if wrong=="shift":expected="unauthorized reflow"
                if expected not in str(e):raise
                return "BLOCKED: "+expected
        cli(c,name,True)
        save(cfg,c)
        report=gate.audit(d,c)
        assert report["tier"]=="deep" and report["casesChecked"]==2
        out=subprocess.run([sys.executable,str(SK/"scripts/quality_gate.py"),str(cfg)],text=True,capture_output=True,timeout=30)
        if out.returncode:raise ValueError(out.stdout)
        final=json.loads(out.stdout);assert final["casesChecked"]==2 and not final["artistFinalApproval"]
        return final
    results={"baseline":initial,"recolor":patch("R2",{"/components/booster/art/fill":"#1670cf"}),"height":patch("R3",{"/components/progressBar/geo/height":96}),
             "mispaint":patch("R4",{"/components/booster/art/fill":"#1670cf"},"thin-outline"),
             "peerPaint":patch("R5",{"/components/booster/art/fill":"#1670cf"},"rogue-peer")}
    if auto:results["unauthorized"]=patch("R6",{"/components/progressBar/geo/height":96},"shift")
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--chromium",required=True);parser.add_argument("--out",type=Path);parser.add_argument("--auto",action="store_true");args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=False);r=run(args.out,args.chromium,args.auto)
    else:
        with tempfile.TemporaryDirectory() as tmp:r=run(Path(tmp),args.chromium,args.auto)
    print(json.dumps(r,ensure_ascii=False,indent=2))
