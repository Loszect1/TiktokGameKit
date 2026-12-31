"""Complete technical QA from the same evidence used by ui_review. No Artist decisions."""
import argparse
import json
import sys
from pathlib import Path

import component_guard as cg
import layout_guard as layout
import ui_review as q


def audit(root, config, verified=None):
    root = root.resolve()

    def read(key):
        return q.load(q.checked_file(root, config[key]))

    side = config["next"]
    next_side = cg.load_side(root, side, verified)
    m, table, ledger, paint, evidence = next_side
    current = {k for k, v in ledger["entries"].items() if v["source"] == "fresh"}
    binding = m.get("componentMaster")
    master = components = roles = None
    layout_hash = m.get("layoutContractSha256")
    if binding:
        master = read("master")
        digest = q.hashfile(q.checked_file(root, config["master"]))
        q.need(binding == {"id": master["id"], "version": master["version"], "sha256": digest},
               "Master pin mismatch")
        q.need(m.get("designSize", master["system"]["reference"]) == master["system"]["reference"], "reference size drift")
        snap = read("after")
        q.need((snap["game"], snap["revision"]) == (m["game"], m["revision"]), "wrong resolved snapshot")
        components = cg.derive(master, snap, digest)
        for state, ids in m["componentInstances"].items():
            signature=m["states"][state].get("componentSignature")
            if signature:
                q.need(signature==q.sig({cid:components[cid] for cid in set(ids.values())}), "stale resolved component inventory")
        roles = cg.case_roles(m, table, components)
        layout_hash = master.get("layoutContractSha256")
        q.need(m.get("layoutContractSha256", layout_hash) == layout_hash, "conflicting layout pins")
    else:
        q.need(not any(k in config for k in ("master", "before", "after", "request")), "unbound component changes")

    if any(k in config for k in ("request", "before", "prior")):
        q.need(binding and all(k in config for k in ("request", "before", "prior")), "incomplete change request")
        report = cg.compare(root, config, next_side)
        report.update(tier="deep", run=ledger["run"])
        return report

    # First build or explicit re-baseline. An edit is not a new baseline.
    if binding:
        q.need(ledger.get("event") in ("baseline", "milestone", "export", "release-check") and current == set(table),
               "component edits require a prior snapshot and an exact allowlist")
    contract = None
    if layout_hash:
        q.need(q.hashfile(q.checked_file(root, config["layoutContract"])) == layout_hash, "wrong layout pin")
        contract = read("layoutContract")
        layout.validate(contract, m["states"])
    else:
        q.need("layoutContract" not in config, "layout contract must be pinned")
    q.need(binding or contract or ledger["tier"] == "standard",
           "deep QA requires renderer bindings or measured layout evidence")
    counts = dict(instances=0, relations=0, inputs=0)
    for key in sorted(current):
        row = ledger["entries"][key]["receipt"]
        state = row["state"]
        if roles is not None:
            actual = paint["cases"][key]
            auto=m["states"][state].get("autoLayout")
            if auto:
                layout.auto_layout(auto,row,components,actual,master["system"]["reference"])
            else:
                q.need(not any(isinstance(components[c]["geo"]["sizePolicy"],dict) for c in roles[key].values()),"axis policies require Auto Layout")
            cg.exact_keys(actual, roles[key], "incomplete visible components")
            for instance, cid in roles[key].items():
                c, value = components[cid], actual[instance]
                q.need(value["component"] == cid and value["semanticState"] ==
                       table[key]["expect"]["componentState:"+instance], "wrong visible instance")
                cg.word(value["locale"], "locale")
                cg.measurement(c, value, evidence, row, master["system"]["reference"])
                if c["family"].endswith(".progress"):
                    cg.loading_probes(key, value, evidence, row, value["rect"])
                counts["instances"] += 1
        if contract:
            name = contract["states"][state]
            if isinstance(name, str):
                nr, na = layout.observe(contract["families"][name], paint["layout"][key], row, evidence,
                                        master["system"]["reference"] if master else m.get("designSize", [1080,1920]))
                counts["relations"] += nr
                counts["inputs"] += na
    if ledger["tier"] == "deep" and current:
        q.need(any(counts.values()), "no measured deep checks for this build")
    return dict(status="TECHNICAL_QA_VERIFIED", game=m["game"], revision=m["revision"],
                run=ledger["run"], tier=ledger["tier"], casesChecked=len(current),
                reused=len(table)-len(current), artistFinalApproval=False, **counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        root = args.config.resolve().parent
        cfg = q.load(args.config)
        result = audit(root, cfg)
        result["ledgerSha256"] = q.hashfile(q.checked_file(root, cfg["next"]["ledger"]))
        text = json.dumps(result, ensure_ascii=False)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                f.write(text+"\n")
        print(text)
        return 0
    except (OSError, ImportError, ValueError, KeyError, TypeError, AttributeError, IndexError) as e:
        print(json.dumps({"status":"BLOCKED","reason":str(e)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
