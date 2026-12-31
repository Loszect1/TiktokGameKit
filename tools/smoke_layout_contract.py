"""Run only the included target fixture, not any user's game. No SDK calls."""
import argparse,copy,json,os,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[1];SK=R/'skills/ui-reskin';sys.path.insert(0,str(SK/'scripts'))
import quality_gate as gate
import layout_guard as guard
import ui_review as q

def run(root, browser):
    contract=SK/'assets/templates/UI_LAYOUT_CONTRACT.example.json'
    cfg=q.load(contract);guard.validate(cfg,cfg["states"])
    subprocess.run(['node',str(R/'tests/fixtures/layout-master/capture.cjs'),str(root),str(contract)],env={**os.environ,'GAMEKIT_CHROME':browser},check=True,timeout=105)
    data=q.load(root/'observations.json');n=a=0
    for case,obj in data.items():
        r,ob=obj['row'],obj['ob'];assert q.hashfile(q.checked_file(root,r['image']))==r['imageSha256']
        spec=cfg['families'][cfg['states'][r['state']]]  # authored sparse/full policies; do not rewrite the contract at runtime
        checks,probes=guard.observe(spec,ob,r,root);n+=checks;a+=probes
    for view in ('phone','tall'):
        assert data[view+'-blue']['row']['imageSha256']!=data[view+'-cream']['row']['imageSha256']
        assert data[view+'-blue']['ob']['nodes']==data[view+'-cream']['ob']['nodes']
        assert data[view+'-sparse']['ob']['nodes']['slot']==data[view+'-cream']['ob']['nodes']['slot']
    # Verify the same captures through the shared review ledger and automatic tier selector.
    import shutil
    dest=root/'layout.json'
    shutil.copyfile(contract,dest)
    m=dict(schema=1,game="layout-test",revision="fixture-v1",mappingComplete=True,unmappedChanges=[],
           units={"ui":{"sha256":q.hashfile(R/"tests/fixtures/layout-master/game.html"),"uses":[],"impact":"local"}},
           layoutContractSha256=q.hashfile(dest),states={})
    index=dict(schema=1,game=m["game"],revision=m["revision"],views={},states={})
    fresh={}
    for key,item in data.items():
        row=item["row"];state=row["state"];width,height=row["bitmap"]
        view=dict(width=width,height=height,safeInsets=[0,0,0,0])
        index["views"][key]=view
        index["states"].setdefault(state,[]).append(key)
        m["states"][state]=dict(route="home/invite",uses=["ui"],expect={"screen":state},checks={"rows":{"min":1}})
        fresh[state+"@"+key]=dict(row,origin="target-runtime",run="layout1",view=view,viewport=key,
             runtimeErrors=[],observed={"screen":state},metrics={"rows":item["rowCount"]},details={"layout":item["ob"]})
    for name,obj in (("map",m),("index",index)):
        (root/(name+".json")).write_text(json.dumps(obj),encoding="utf8")
    ledger=q.verify(m,index,None,fresh,root,"baseline","layout1")
    report=gate.audit(root,dict(layoutContract=dest.name,next=dict(map="map.json",index="index.json",evidenceRoot=".")),ledger)
    assert report["tier"]=="deep" and report["relations"]==n and report["inputs"]==a
    return {'fixture':'included DOM browser fixture, not production runtime or device','cases':len(data),'layoutChecks':n,'trustedTapsAfterResizeAndScroll':a,'verified':True}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--browser',default=os.environ.get('GAMEKIT_CHROME','chromium'));p.add_argument('--out',type=Path);opts=p.parse_args()
    if opts.out:opts.out.mkdir(parents=True,exist_ok=True);print(json.dumps(run(opts.out,opts.browser)))
    else:
        with tempfile.TemporaryDirectory() as d:print(json.dumps(run(Path(d),opts.browser)))
