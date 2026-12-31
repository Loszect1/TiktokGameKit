"""Plan a complete Gallery; verify genuine target-runtime receipts. Python 3.10+.
No network, shell, game mutations, approvals or target-specific assumptions.
"""
import argparse
import hashlib
import json
import math
import re
import struct
import sys
from pathlib import Path


def need(ok, message):
    if not ok:
        raise ValueError(message)


def mapping(value, name):
    need(isinstance(value, dict) and value and all(isinstance(k, str) and k.strip() for k in value), name + " must be a nonempty object")
    return value


def ids(value, name, empty=False):
    need(isinstance(value, list) and (empty or value) and all(isinstance(x, str) and x.strip() for x in value)
         and len(set(value)) == len(value), name + " must be a list of unique IDs")
    return value


def natural(value):
    return type(value) is int and value > 0


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def load(file):
    def no_duplicates(pairs):
        d = {}
        for k, v in pairs:
            need(k not in d, "duplicate JSON key: " + k)
            d[k] = v
        return d
    return json.loads(Path(file).read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicates)


def canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def sig(obj):
    return hashlib.sha256(canon(obj).encode()).hexdigest()


def hashfile(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _oldhash(f)


def _oldhash(f):
    h = hashlib.sha256()
    for block in iter(lambda: f.read(65536), b""):
        h.update(block)
    return h.hexdigest()


def checked_file(root, rel):
    need(isinstance(rel, str) and rel.strip() and not Path(rel).is_absolute(), "artifact path must be relative")
    p = (root / rel).resolve()
    need(p.is_relative_to(root.resolve()) and p.is_file(), "missing or outside evidence directory: " + rel)
    return p


def sha(h, label):
    need(isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h), "missing SHA-256: " + label)


GLOBAL = {"global-font", "expand", "renderer", "camera", "ui-framework", "capture-adapter", "global"}


def cases(m, index):
    need(m.get("schema") == index.get("schema") == 1, "unsupported map/runtime-index schema")
    for k in ("game", "revision"):
        need(isinstance(m.get(k), str) and m[k].strip() and m[k] == index.get(k), "runtime-index mismatch: " + k)
    need(type(m.get("mappingComplete")) is bool, "declare mappingComplete")
    ids(m.get("unmappedChanges"), "unmappedChanges", True)
    runtime = mapping(index["states"], "player state index")
    views = mapping(index["views"], "viewports")
    states = mapping(m["states"], "mapped states")
    need(set(runtime) == set(states), "player index/map coverage mismatch: " + str(sorted(set(runtime) ^ set(states))[:10]))
    units = mapping(m["units"], "units")
    digests = {}
    visiting = set()

    def digest(k):
        if k in digests:
            return digests[k]
        need(k in units, "unknown dependency: " + k)
        need(k not in visiting, "dependency cycle: " + k)
        visiting.add(k)
        u = units[k]
        sha(u["sha256"], k)
        need(u["impact"] in GLOBAL | {"local"}, "unclassified impact: " + k)
        digests[k] = sig([u["sha256"], u["impact"], {p: digest(p) for p in ids(u["uses"], k+".uses", True)}])
        visiting.remove(k)
        return digests[k]

    for k in units:
        digest(k)
    g = sig({k: digests[k] for k in units if units[k]["impact"] in GLOBAL})
    if "designSize" in m:
        need(len(m["designSize"]) == 2 and all(natural(v) for v in m["designSize"]), "invalid design size")
        g = sig([g,m["designSize"]])
    if "layoutContractSha256" in m:
        sha(m["layoutContractSha256"], "layout")
        g = sig([g, m["layoutContractSha256"]])
    # Shared design rules live once in the project map. Local variants affect only their states.
    master = m.get("master")
    if master is not None:
        mapping(master, "master")
        mapping(master["families"], "families")
        need(isinstance(master.get("version"), str) and master["version"].strip(), "master version")
        g = sig([g, master])
    binding = m.get("componentMaster")
    instances_by_state = m.get("componentInstances")
    if binding is not None or instances_by_state is not None:
        need(master is None, "use a pinned Master or inline family rules, not both")
        need(isinstance(binding, dict) and all(isinstance(binding.get(k), str) and binding[k].strip()
             for k in ("id", "version")), "missing Master identity")
        sha(binding["sha256"], "Master")
        need(isinstance(instances_by_state, dict) and set(instances_by_state) == set(states)
             and all(isinstance(x, dict) for x in instances_by_state.values()), "incomplete component inventory")
        g = sig([g, binding])
    out = {}
    for k, view in views.items():
        need(natural(view.get("width")) and natural(view.get("height")), "invalid logical viewport: " + k)
        need(isinstance(view.get("safeInsets"), list) and len(view["safeInsets"]) == 4 and
             all(number(n) and n >= 0 for n in view["safeInsets"]), "invalid safeInsets: " + k)
    for k, s in states.items():
        need("@" not in k and isinstance(s["route"], str) and s["route"].strip(), "invalid state/route: " + k)
        mapping(s["expect"], k + ".expect")
        need(isinstance(s["expect"].get("screen"), str) and s["expect"]["screen"].strip(), "expect actual visible screen for " + k)
        actions = ids(s.get("actions", []), k + ".actions", True)
        need(set(actions) == {x[7:] for x in s["expect"] if x.startswith("action:")}, "declare an expected observable for each callback: " + k)
        bounds = dict(s.get("checks", {}))
        instances = s.get("instances", {})
        if instances:
            need(master is not None, "component instances require master")
            for slot, spec in mapping(instances, "instances").items():
                family = mapping(master["families"][spec["family"]], "component family")
                variant = spec.get("override", {})
                need(isinstance(variant, dict) and set(variant) <= set(family), "unknown override")
                for prop, rule in {**family, **variant}.items():
                    metric = slot + "." + prop
                    need(metric not in bounds, "duplicate constraint: " + metric)
                    bounds[metric] = rule
        mapping(bounds, k + ".checks")
        for name, v in bounds.items():
            need(isinstance(v, dict) and v and not (set(v) - {"min", "max"}) and all(number(n) for n in v.values())
                 and v.get("min", -math.inf) <= v.get("max", math.inf), "invalid metric bounds: " + k + ":" + name)
        if "autoLayout" in s:
            mapping(s["autoLayout"]["spec"], "layout tree")
        dependencies = {p: digest(p) for p in ids(s["uses"], k+".uses")}
        for v in ids(runtime[k], k + ".requiredViews"):
            need(v in views and "@" not in v, "unknown or invalid viewport: " + v)
            key = k + "@" + v
            out[key] = {"state": k, "viewport": v, "view": views[v], "route": s["route"], "expect": s["expect"], "checks": bounds,
                        "fingerprint": sig([m["game"], k, v, views[v], s, dependencies, g] + ([instances_by_state[k]] if binding else []))}
    return out, g


def proof(row, req, root, *, wanted_revision=None, wanted_run=None):
    need(isinstance(row, dict) and row.get("origin") == "target-runtime", "missing target-runtime receipt")
    for k, want in [("revision", wanted_revision), ("run", wanted_run)]:
        need(isinstance(row.get(k), str) and row[k].strip() and (want is None or row[k] == want), k + " mismatch")
    for k in ("state", "viewport", "route", "view"):
        need(canon(row.get(k)) == canon(req[k]), "wrong " + k)
    actual = mapping(row.get("observed"), "observed runtime facts")
    for k, val in req["expect"].items():
        need(k in actual and canon(actual[k]) == canon(val), "not in requested state/action: " + k)
    measurements = mapping(row.get("metrics"), "runtime measurements")
    for k, limits in req["checks"].items():
        val = measurements.get(k)
        need(number(val) and limits.get("min", -math.inf) <= val <= limits.get("max", math.inf), "metric failed/missing: " + k)
    need(row.get("runtimeErrors") == [], "runtime errors or missing console evidence")
    sha(row.get("imageSha256"), "PNG")
    f = checked_file(root, row.get("image"))
    need(hashfile(f) == row["imageSha256"], "PNG hash mismatch")
    with f.open("rb") as stream:
        head = stream.read(24)
    need(len(head) == 24 and head[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", "not a PNG")
    w, h = struct.unpack(">II", head[16:])
    dims = row.get("bitmap")
    need(dims == [w, h] and natural(w) and natural(h), "bitmap dimensions mismatch")
    # Physical pixels may differ from logical viewport by a uniform device scale.
    vp = req["view"]
    scale = row.get("devicePixelRatio", 1)
    need(number(scale) and scale > 0 and abs(w - vp["width"]*scale) <= 0.51 and abs(h - vp["height"]*scale) <= 0.51, "bitmap dimensions differ from actual viewport/devicePixelRatio")


def classify(m, reasons, capture):
    """Risk determines depth independently of the number of changed screens."""
    triggers = []
    if capture:
        if "global-input-changed" in reasons and (m.get("componentMaster") or m.get("layoutContractSha256")):
            triggers.append("global-input-changed")
        risk = m.get("risks", [])
        ids(risk, "risks", True)
        triggers.extend(risk)
        if m.get("componentMaster"):
            triggers.append("bound-components")
        if m.get("layoutContractSha256"):
            triggers.append("layout-contract")
    return ("deep" if triggers else "standard"), sorted(set(triggers))


def make_plan(m, index, old, root, event, run):
    table, glob = cases(m, index)
    need(isinstance(run, str) and run.strip(), "missing run ID")
    reasons = []
    if m.get("risks"):
        reasons.append("explicit-risk")
    if event not in ("edit", "release-check"):
        reasons.append(event)
    if not old:
        reasons.append("no-baseline")
    else:
        need(old.get("schema") == 1 and old.get("game") == m["game"], "baseline belongs to another schema/project")
        need(old.get("run") != run, "use a new run ID")
        if m.get("componentMaster") or m.get("layoutContractSha256"):
            if old.get("guard") != "VERIFIED":
                reasons.append("missing-quality-record")
        if old.get("guard") == "PENDING":
            reasons.append("unfinished-deep-check")
        if old.get("guard") == "VERIFIED":
            need(old.get("qualityHash") == sig({k:v for k,v in old.items() if k!="qualityHash"}), "changed quality record")
        if old.get("status") != "EVIDENCE_VERIFIED":
            reasons.append("unverified-baseline")
        if old.get("globalSignature") != glob:
            reasons.append("global-input-changed")
        if old.get("mappingComplete") is not True:
            reasons.append("prior-incomplete-map")
    if not m["mappingComplete"] or m["unmappedChanges"]:
        reasons.append("unmapped-impact")
    entries = (old or {}).get("entries", {})
    removed = sorted(set(entries) - set(table))
    # An index may itself be stale. Do not drop prior player entries without an explanation.
    retired = m.get("retiredCaptures", {})
    need(isinstance(retired, dict), "retiredCaptures must be an object")
    need(all(isinstance(retired.get(k), str) and retired[k].strip() for k in removed),
         "prior player captures disappeared without an explicit retirement: " + str([k for k in removed if not retired.get(k)][:8]))
    capture, reuse = {}, []
    for k, req in sorted(table.items()):
        if reasons:
            capture[k] = "full"
            continue
        was = entries.get(k)
        if not was or was.get("fingerprint") != req["fingerprint"]:
            capture[k] = "new/changed dependency, route or fixture"
            continue
        try:
            proof(was.get("receipt"), req, root)
        except (ValueError, KeyError, TypeError, OSError) as e:
            capture[k] = str(e)
        else:
            reuse.append(k)
    if event == "release-check" and (capture or removed or old.get("revision") != m["revision"]
                                      or old.get("mode") != "full" or old.get("reused") != 0):
        reasons.append("release-needs-current-full-run")
        capture, reuse = {key: "full" for key in table}, []
    if event == "release-check" and reuse:
        for key in reuse:
            proof(entries[key]["receipt"], table[key], root, wanted_revision=m["revision"], wanted_run=old["run"])
    tier, triggers = classify(m, reasons, capture)
    return {"tier": tier, "triggers": triggers, "schema": 1, "game": m["game"], "revision": m["revision"], "run": run, "mode": "full" if reasons else "delta",
            "fullReasons": reasons, "capture": capture, "reuse": reuse, "retired": removed}, table, glob


def verify(m, index, old, evidence, root, event, run):
    plan, table, glob = make_plan(m, index, old, root, event, run)
    need(isinstance(evidence, dict) and set(evidence) == set(plan["capture"]), "missing or extra fresh runtime receipts")
    if event in ("export", "release-check"):
        need(m["mappingComplete"] and not m["unmappedChanges"], "resolve missing mappings before release")
    entries = {}
    files = {}
    for k, req in sorted(table.items()):
        fresh = k in plan["capture"]
        row = evidence[k] if fresh else old["entries"][k]["receipt"]
        if fresh:
            try:
                proof(row, req, root, wanted_revision=m["revision"], wanted_run=run)
            except (KeyError, OSError, TypeError, ValueError) as e:
                raise ValueError(k + ": " + str(e)) from e
        auto = m["states"][req["state"]].get("autoLayout")
        if fresh and auto and not m.get("componentMaster"):
            import layout_guard
            layout_guard.auto_layout(auto, row, reference=m.get("designSize"))
        entries[k] = {"fingerprint": req["fingerprint"], "source": "fresh" if fresh else "reused", "receipt": row}
        files.setdefault(row["imageSha256"], []).append(k)
    # Identical bytes can be legitimate (hidden action state); flag to compare. Never infer PASS visually.
    return {"schema": 1, "game": m["game"], "revision": m["revision"], "run": run, "globalSignature": glob,
            "mappingComplete": m["mappingComplete"] and not m["unmappedChanges"], "entries": entries,
            "sameImageGroups": [v for v in files.values() if len(v) > 1],
            "fresh": len(plan["capture"]), "reused": len(plan["reuse"]), "mode": plan["mode"],
            "event": event, "tier": plan["tier"], "triggers": plan["triggers"],
            "guard": "PENDING" if plan["tier"] == "deep" or m.get("componentMaster") or m.get("layoutContractSha256") else "STANDARD",
            "status": "EVIDENCE_VERIFIED", "artistApproved": False}


def diff_images(before, after):
    # Optional: report visual change, not a style pass/fail. No rescale/resample.
    try:
        from PIL import Image, ImageChops
    except ImportError as exc:
        raise ValueError("pixel diff needs Pillow; use the target's existing comparator or report BLOCKED") from exc
    with Image.open(before) as a, Image.open(after) as b:
        need(a.size == b.size, "compare only matched bitmap sizes")
        delta = ImageChops.difference(a.convert("RGBA"), b.convert("RGBA"))
        channels = delta.split()
        mask = channels[0]
        for ch in channels[1:]:
            mask = ImageChops.lighter(mask, ch)
        return {"pixelsChanged": a.width*a.height-mask.histogram()[0], "bounds": mask.getbbox(),
                "bitmap": list(a.size), "artistApproved": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("plan", "verify"):
        p = sub.add_parser(cmd)
        for n in ("map", "index", "out", "evidence-root"):
            p.add_argument("--" + n, type=Path, required=True)
        p.add_argument("--previous", type=Path)
        p.add_argument("--event", choices=["baseline","edit","milestone","export","release-check"], required=True)
        p.add_argument("--run", required=True)
        if cmd == "verify":
            p.add_argument("--gate", type=Path)
            p.add_argument("--receipts", type=Path, required=True)
    p = sub.add_parser("diff")
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "diff":
            print(json.dumps(diff_images(args.before, args.after)))
            return 0
        output = args.out.resolve()
        inputs = [x for x in (args.map, args.index, args.previous, getattr(args, "receipts", None)) if x]
        need(not output.exists() and output not in [x.resolve() for x in inputs], "use a new output path; keep the previous ledger")
        m, i = load(args.map), load(args.index)
        old = load(args.previous) if args.previous else None
        if args.cmd == "plan":
            result = make_plan(m, i, old, args.evidence_root, args.event, args.run)[0]
            summary = {k: result[k] for k in ("mode","fullReasons")}
            summary.update(capture=len(result["capture"]),reuse=len(result["reuse"]),retired=len(result["retired"]))
        else:
            result = verify(m, i, old, load(args.receipts), args.evidence_root, args.event, args.run)
            summary = {k: result[k] for k in ("status","mode","fresh","reused")}
            summary["sameImageAlerts"] = len(result["sameImageGroups"])
        summary.update(tier=result["tier"], triggers=result["triggers"])
        if args.cmd == "verify":
            if args.gate and result["guard"] == "STANDARD":
                raise ValueError("gate supplied without a bound Master, layout or risk")
            if result["guard"] == "PENDING":
                if not result["fresh"] and old and old.get("guard") == "VERIFIED":
                    result["quality"] = {"reusedFrom":old["qualityHash"],"artistFinalApproval":False}
                else:
                    need(args.gate, "deep QA needs --gate path/to/config.json for this run")
                    import quality_gate
                    cfg = load(args.gate)
                    root = args.gate.resolve().parent
                    side = cfg["next"]
                    for key,path in (("map",args.map),("index",args.index),("evidenceRoot",args.evidence_root),("ledger",args.out)):
                        need((root / side[key]).resolve() == path.resolve(), "gate input mismatch: "+key)
                    if "prior" in cfg:
                        need(args.previous and (root / cfg["prior"]["ledger"]).resolve()==args.previous.resolve(),
                             "change request and delta must reference same baseline")
                    result["quality"] = quality_gate.audit(root,cfg,result)
                result["guard"] = "VERIFIED"
                result["qualityHash"] = sig(result)
            summary["guard"] = result["guard"]
        with output.open("x", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")
        print(json.dumps(summary))
        return 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError, ImportError, IndexError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
