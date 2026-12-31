"""Pack local UI PNGs for the portable runtime. Requires Pillow only at build time."""
import argparse, io, json, math, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "assets" / "sprite9"

def pack_group(p, root, kind):
    from PIL import Image
    target=p['id']; d=p.get(kind, []); rows=[]; seen=set();pmax=p.get('maxSize',4096)
    if type(pmax) is not int or not 1 <= pmax <= 16384:
        raise ValueError("invalid maxSize")
    if not isinstance(d,list):raise ValueError('explicit icon inventory required')
    def get(file):
        path=(root/file).resolve()
        if not path.is_relative_to(root.resolve()):raise ValueError('asset escapes project')
        return path
    for v in d:
        id=v['id']
        if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9.:-]*(?:[-_][a-zA-Z0-9.:-]+)*',id) or id in seen:raise ValueError('invalid or duplicate UI icon: '+id)
        seen.add(id)
        if v.get('kind')!=('ui-icon' if kind=='icons' else 'ui-slice'):raise ValueError('not a UI icon (do not pack pets/characters): '+id)
        with Image.open(get(v['file'])) as src:
            if src.format!='PNG':raise ValueError('bake approved artwork to lossless PNG first: '+id)
            im=src.convert('RGBA')
        x,y,w,h=v.get('rect',[0,0,*im.size])
        if min(x,y)<0 or min(w,h)<1 or x+w>im.width or y+h>im.height:raise ValueError('out-of-bounds source rect: '+id)
        crop=im.crop((x,y,x+w,y+h)); ss=v.get('sourceSize',[w,h]); off=v.get('offset',[0,0])
        if off[0]<0 or off[1]<0 or off[0]+w>ss[0] or off[1]+h>ss[1]:raise ValueError('bad source size/trim offset '+id)
        rows.append((id,crop,ss,off,v.get('pivot',[.5,.5]),v.get('sourceId',id)))
    if sorted(seen)!=sorted(p.get('iconScope' if kind=='icons' else 'sliceScope', [])):raise ValueError('UI icon coverage mismatch')
    rows.sort(key=lambda v:v[0]);wide=max([c.width+4 for _,c,*_ in rows]or[1]);area=sum((c.width+4)*(c.height+4) for _,c,*_ in rows)
    W=min(pmax,2**math.ceil(math.log2(max(1,wide,math.sqrt(area)))))
    if wide>pmax:raise ValueError('one icon exceeds limit')
    while True:
        x=y=line=0;positions=[]
        for _,im,*_ in rows:
            w,h=im.size
            if x+w+4>W:y+=line;line=0;x=0
            positions.append((x+2,y+2));x+=w+4;line=max(line,h+4)
        H=max(1,y+line)
        if H<=pmax:break
        if W==pmax:raise ValueError('one required icon atlas would overflow target limit; no silent rescale/split')
        W=min(pmax,W*2)
    out=Image.new('RGBA',(W,H));frames={}
    for (id,c,ss,off,pivot,source),(x,y) in zip(rows,positions):
        w,h=c.size;out.paste(c,(x,y));frames[id]={'kind':'ui-icon' if kind=='icons' else 'ui-slice','rect':[x,y,w,h],'sourceSize':ss,'offset':off,'pivot':pivot,'source':source}
        for a,b,n,m,X,Y,N,M in [(0,0,1,h,-2,0,2,h),(w-1,0,1,h,w,0,2,h),(0,0,w,1,0,-2,w,2),(0,h-1,w,1,0,h,w,2),(0,0,1,1,-2,-2,2,2),(w-1,0,1,1,w,-2,2,2),(0,h-1,1,1,-2,h,2,2),(w-1,h-1,1,1,w,h,2,2)]:
            out.paste(c.crop((a,b,a+n,b+m)).resize((N,M),Image.Resampling.NEAREST),(x+X,y+Y))
        if out.crop((x,y,x+w,y+h)).tobytes()!=c.tobytes():raise ValueError('changed icon pixels: '+id)
    b=io.BytesIO();out.save(b,'PNG')
    if kind == "slices":
        for item in d:
            frame = frames[item["id"]]
            l, top, r, bottom = item["insets"]
            density = item.get("density", 1)
            if (any(type(v) is not int or v < 0 for v in item["insets"])
                    or l+r >= frame["rect"][2] or top+bottom >= frame["rect"][3]
                    or type(density) not in (int,float) or not math.isfinite(density) or density <= 0):
                raise ValueError("invalid slice insets/density")
            frame.update(insets=item["insets"], density=density)
    meta = dict(format="gks-atlas/1", type=kind, target=target, image=f"ui-{kind}.png",
                size=dict(w=W,h=H), extrude=2, frames=frames)
    if kind == "slices":
        meta["typography"] = p.get("typography", {})
    return b.getvalue(), meta


def build(src, out):
    src, out = Path(src).resolve(), Path(out).resolve()
    manifest = json.loads(src.read_text(encoding="utf-8"))
    if not manifest.get("id") or not (manifest.get("icons") or manifest.get("slices")):
        raise ValueError("missing target or UI inventory")
    packs = [pack_group(manifest, src.parent, k) for k in ("icons", "slices")]
    out.mkdir(parents=True, exist_ok=False)
    for data, meta in packs:
        image = out / meta["image"]
        image.write_bytes(data)
        image.with_suffix(".json").write_text(json.dumps(meta, indent=2, allow_nan=False), encoding="utf-8")
    shutil.copyfile(ROOT / "runtime.js", out / "sprite9-runtime.js")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    build(args.manifest, args.out)
