"""Build the component inventory and delta inputs from an engine's resolved scene export."""
import argparse
import json
import sys
from pathlib import Path

import component_guard as cg
import ui_review as q


def bind(m, scene, master_path, layout_path=None, previous=None):
    master = q.load(master_path)
    cg.validate(master)
    digest = q.hashfile(master_path)
    identity = dict(id=master["id"],version=master["version"],sha256=digest)
    if previous:
        q.need(previous["game"] == m["game"], "cross-project baseline")
        prior = previous["componentMaster"]
        if prior["sha256"] != digest:
            version = lambda s: tuple(int(n) for n in s.split("."))
            q.need(identity["id"] == prior["id"] and version(identity["version"]) > version(prior["version"]),
                   "changed Master bytes require a new version of the same family")
    q.need((scene["game"],scene["revision"]) == (m["game"],m["revision"]), "scene revision mismatch")
    q.need("master" not in m, "remove duplicate inline family constraints before binding")
    q.need(set(m["states"]) == set(scene["states"]), "source and scene states differ")
    if layout_path:
        q.need(master.get("layoutContractSha256") == q.hashfile(layout_path), "wrong layout contract")
        cg.lay.validate(q.load(layout_path), m["states"])
    else:
        q.need("layoutContractSha256" not in master, "missing pinned layout contract")
    resolved = scene["components"]
    q.need(set(resolved) == set(master["components"]), "unmapped or missing component family")
    overrides = {}
    for cid, base in master["components"].items():
        for section in ("art","geo","type"):
            for key, value in base.get(section,{}).items():
                candidate = resolved[cid][section][key]
                if not cg.same(value, candidate):
                    overrides[f"/components/{cid}/{section}/{key}"] = candidate
    snapshot = dict(schema=1,game=m["game"],revision=m["revision"],masterSha256=digest,overrides=overrides)
    q.need(cg.same(cg.derive(master,snapshot,digest),resolved), "untracked design or identity drift")
    m["componentMaster"] = identity
    m["componentInstances"] = {}
    m["designSize"] = master["system"]["reference"]
    for state, instances in scene["states"].items():
        target = m["states"][state]
        q.need("instances" not in target, "do not duplicate inline component rules")
        ids = {}
        for slot, obj in instances.items():
            cid = obj["component"]
            q.need(cg.TOKEN.fullmatch(slot) and obj["state"] in resolved[cid]["states"], "unknown component state")
            ids[slot] = cid
            key = "componentState:"+slot
            q.need(target["expect"].setdefault(key, obj["state"]) == obj["state"], "state expectation mismatch")
        q.need(set(k for k in target["expect"] if k.startswith("componentState:")) ==
               {"componentState:"+slot for slot in ids}, "stale component state")
        m["componentInstances"][state] = ids
        target["componentSignature"] = q.sig({cid:resolved[cid] for cid in set(ids.values())})
    return m, snapshot


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("map","master","scene","out","layout","previous"):
        p.add_argument("--"+name,type=Path,required=name not in ("layout","previous"))
    a = p.parse_args()
    try:
        data, snap = bind(q.load(a.map),q.load(a.scene),a.master,a.layout,q.load(a.previous) if a.previous else None)
        a.out.mkdir(parents=True,exist_ok=False)
        for name,value in (("map",data),("snapshot",snap)):
            with (a.out/(name+".json")).open("x",encoding="utf-8") as f:
                json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)
        print(json.dumps(dict(states=len(data["states"]),overrides=len(snap["overrides"]))))
    except (ImportError,ValueError,TypeError,KeyError,AttributeError,OSError) as exc:
        print(json.dumps(dict(status="BLOCKED",reason=str(exc))),file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
