"""Create a small contact sheet of VERIFIED fresh/flagged cases; preserve the complete Artist Gallery.
No files changed unless the caller supplies a new PNG output; --flag can include reused cases.
"""
import argparse,json,sys
from pathlib import Path
import ui_review as q


def make(ledger,root,out,flags=(),max_tiles=12):
    from PIL import Image,ImageDraw
    q.need(ledger.get("status")=="EVIDENCE_VERIFIED" and isinstance(ledger.get("entries"),dict),"verified ledger required")
    q.need(not out.exists() and 1<=max_tiles<=24,"use a new output; 1..24 tiles")
    entries=ledger["entries"];flag=set(flags)|{k for group in ledger.get("sameImageGroups",[]) for k in group}
    q.need(not flag-set(entries),"unknown flagged Gallery case")
    ordered=sorted(k for k in entries if k in flag)+sorted(k for k,e in entries.items() if e["source"]=="fresh" and k not in flag)
    chosen=ordered[:max_tiles]
    report={"gallery":len(entries),"fresh":sum(e["source"]=="fresh" for e in entries.values()),"reused":sum(e["source"]=="reused" for e in entries.values()),
            "flagged":len(flag),"shown":chosen,"remaining":len(ordered)-len(chosen),"scale":"overview-only","errors":0}
    if not chosen:return report
    cols=min(4,len(chosen));img=Image.new("RGB",(cols*180,((len(chosen)+cols-1)//cols)*230),"#15202a");draw=ImageDraw.Draw(img)
    for i,k in enumerate(chosen):
        r=entries[k]["receipt"];file=q.checked_file(root,r["image"]);q.need(q.hashfile(file)==r["imageSha256"],"stale image: "+k)
        with Image.open(file) as s:
            q.need(list(s.size)==r["bitmap"] and s.format=="PNG","unexpected capture size/format")
            tile=s.convert("RGB");tile.thumbnail((172,196),Image.Resampling.LANCZOS)
        x,y=i%cols*180,i//cols*230;img.paste(tile,(x+(180-tile.width)//2,y+(200-tile.height)//2))
        label=("! " if k in flag else "")+k;draw.text((x+4,y+202),label[:23],fill="white");draw.text((x+4,y+214),label[23:46],fill="white")
    with out.open("xb") as f:img.save(f,"PNG")
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("ledger",type=Path);p.add_argument("evidence",type=Path);p.add_argument("out",type=Path);p.add_argument("--flag",action="append",default=[]);p.add_argument("--max",type=int,default=12)
    a=p.parse_args()
    try:print(json.dumps(make(q.load(a.ledger),a.evidence,a.out,a.flag,a.max),ensure_ascii=False))
    except (ValueError,OSError,KeyError,TypeError,ImportError) as e:print(json.dumps({"status":"BLOCKED","errors":1,"reason":str(e)}));sys.exit(2)
