"""Update a review map from real, scoped source bytes; do not ingest binary payloads into chat.
Python 3.10+. Supply EXACT unit files plus explicit relevant source roots (include config/art/renderer).
Run before ui_review.py. No shell execution, implicit ignores or writes to game sources.
"""
import argparse
import json
import sys
from pathlib import Path
import ui_review as q


def snap(root, bindings, template, prior=None):
    root = root.resolve()
    q.need(root.is_dir() and bindings["game"] == template["game"], "wrong project")
    q.need(bindings.get("schema")==1 and set(bindings["files"])==set(template["units"]), "every unit needs file bindings")
    def local(s):
        q.need(isinstance(s,str) and s and not Path(s).is_absolute(), "use project-relative paths")
        p=(root/s).resolve()
        q.need(p.is_relative_to(root), "outside project root")
        return p
    files={}
    for raw in q.ids(bindings["include"],"source roots"):
        p=local(raw)
        q.need(p.exists(), "missing source root "+raw)
        paths=[p] if p.is_file() else p.rglob("*")
        for f in paths:
            q.need(not f.is_symlink() and f.resolve().is_relative_to(root), "symlink in source inventory")
            if f.is_file():
                name=f.relative_to(root).as_posix()
                if name not in files: files[name]=q.hashfile(f)
    q.need(files, "empty source inventory")
    owned={}
    for u,names in bindings["files"].items():
        q.ids(names,u+".files")
        for n in names:
            q.need(n in files,"source missing or outside declared roots: "+n)
            owned.setdefault(n,[]).append(u)
        template["units"][u]["sha256"]=q.sig({n:files[n] for n in sorted(names)})
    # New/unowned source files are always visible even without a previous snapshot.
    unknown=set(files)-set(owned)
    if prior is not None:
        q.need(prior.get("game")==template["game"] and prior.get("schema")==1,"wrong prior snapshot")
        for n in set(prior["files"])-set(files):
            # Removing an owned input is represented by its parent unit hash changing;
            # a source no longer referenced by any still-declared unit needs a full run.
            if not prior["owners"].get(n) or not any(u in template["units"] for u in prior["owners"][n]):
                unknown.add("removed:"+n)
        if sorted(bindings["include"])!=prior.get("include"):
            unknown.add("source-roots-changed")
    # Preserve caller's manual unresolved changes. A clean scanned map is not
    # a guarantee of coverage of undeclared external inputs or third-party services.
    template["unmappedChanges"]=sorted(set(template["unmappedChanges"])|unknown)
    return template,{"schema":1,"game":template["game"],"revision":template["revision"],
                     "include":sorted(bindings["include"]),"files":files,"owners":owned}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("root","bindings","map","out","snapshot"):
        p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--prior",type=Path)
    o=p.parse_args()
    try:
        dest=[o.out.resolve(),o.snapshot.resolve()]
        q.need(dest[0]!=dest[1] and all(not f.exists() for f in dest),"use new output paths")
        m,s=snap(o.root,q.load(o.bindings),q.load(o.map),q.load(o.prior) if o.prior else None)
        for f,data in zip(dest,(m,s)):
            with f.open("x",encoding="utf-8") as stream:
                stream.write(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+"\n")
        print(json.dumps({"files":len(s["files"]),"units":len(m["units"]),"unmapped":len(m["unmappedChanges"])}))
    except (ValueError,KeyError,OSError,TypeError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}),file=sys.stderr);return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
