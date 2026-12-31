"""Compare whole-game UI observations against the pre-reskin inventory (Python 3.9+)."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def mapping(value, label):
    require(isinstance(value, dict) and all(map(filled, value)), f"{label}: expected named entries")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def ids(items, label):
    require(isinstance(items, list) and all(map(filled, items)), f"{label}: expected ID list")
    require(len(set(items)) == len(items), f"{label}: duplicate ID")
    return set(items)


class Report:
    def __init__(self):
        self.errors = []
        self.missing = []
        self.summary = []

    def evidence(self, obj, key, label):
        if not filled(obj.get(key)):
            self.missing.append(f"{label}: missing {key}")

    def unresolved(self, obj, label):
        for issue in sorted(ids(obj["unresolved"], label)):
            self.missing.append(f"{label}: {issue}")

    def compare(self, expected, observed, label):
        for item in sorted(set(expected) - set(observed)):
            self.missing.append(f"{label}: missing {item}")
        for item in sorted(set(observed) - set(expected)):
            self.errors.append(f"{label}: unexpected {item}")

    @property
    def code(self):
        return 1 if self.errors else 3 if self.missing else 0


def inventory(plan, report):
    mapping(plan, "inventory")
    for key in ("inventory_id", "baseline"):
        require(filled(plan.get(key)), f"missing {key}")
    discovery = mapping(plan["discovery"], "discovery")
    for key in ("entry_points", "bindings", "catalog", "outside_gameplay"):
        report.evidence(discovery, key, "discovery")
    report.unresolved(plan, "inventory")
    screens = mapping(plan["screens"], "screens")
    assets = mapping(plan["assets"], "assets")
    require(screens and assets, "empty inventory")
    used = set()
    states = {}
    for screen, info in screens.items():
        mapping(info, screen)
        report.evidence(info, "source", screen)
        variants = mapping(info["states"], screen)
        require(variants, f"{screen}: empty states")
        for state, refs in variants.items():
            refs = ids(refs, f"{screen}/{state}")
            require(refs, f"{screen}/{state}: no UI bindings")
            states[screen, state] = refs
            used.update(refs)

    counts = Counter()
    for name, item in assets.items():
        mapping(item, name)
        report.evidence(item, "source", name)
        action = item.get("action")
        require(action in ("reskin", "reuse", "preserve", "exclude"), f"{name}: invalid action")
        counts[action] += 1
        if action != "reskin":
            report.evidence(item, "reason", name)
        if action == "exclude" and name in used:
            report.errors.append(f"{name}: excluded but used")
        if action != "exclude" and name not in used:
            report.missing.append(f"{name}: missing screen/state binding")
    for name in sorted(used - assets.keys()):
        report.errors.append(f"undeclared asset: {name}")
    totals = mapping(discovery["totals"], "discovery.totals")
    for key, count in (("screens", len(screens)), ("states", len(states)), ("assets", len(assets))):
        expected = totals.get(key)
        if expected is None:
            report.missing.append(f"discovery: missing independent count for {key}")
        else:
            require(type(expected) is int and expected >= 0, f"invalid total for {key}")
            if expected != count:
                report.errors.append(f"{key}: inventory {count}, discovery {expected}")
    report.summary.append(f"Inventory {plan['inventory_id']}: {len(screens)} screens, "
                          f"{len(states)} states, {len(assets)} assets {dict(counts)}")
    return states


def check_states(plan, states, observed, report):
    screens = mapping(observed["screens"], "observed screens")
    report.compare(plan["screens"], screens, "screens")
    passed = Counter()
    for screen, expected in plan["screens"].items():
        variants = mapping(screens.get(screen, {}), screen)
        report.compare(expected["states"], variants, screen)
        for state in expected["states"].keys() & variants.keys():
            label = f"{screen}/{state}"
            item = mapping(variants[state], label)
            before = len(report.errors) + len(report.missing)
            refs = ids(item.get("assets", []), label)
            report.compare(states[screen, state], refs, label)
            for key in ("gallery", "runtime"):
                report.evidence(item, key, label)
            status = item.get("status", "pending")
            require(status in ("pass", "fail", "pending"), f"{label}: invalid status")
            if status == "fail":
                report.errors.append(f"{label}: QA failed")
            elif status == "pending":
                report.missing.append(f"{label}: pending QA")
            if before == len(report.errors) + len(report.missing):
                passed[screen] += 1
    complete = sum(passed[s] == len(spec["states"]) and
                   set(screens.get(s, {})) == set(spec["states"])
                   for s, spec in plan["screens"].items())
    report.summary.append(f"State QA: {complete}/{len(plan['screens'])} screens, "
                          f"{sum(passed.values())}/{len(states)} states")


def audit(plan, review=None, build=None):
    report = Report()
    states = inventory(plan, report)
    if review is None:
        require(build is None, "--build requires a coverage file")
        return report
    require(filled(build), "supply --build for the current review")
    mapping(review, "coverage")
    if review.get("inventory_id") != plan["inventory_id"] or review.get("review_build") != build:
        report.errors.append("inventory_id or review_build mismatch, discard stale evidence")
        return report
    report.evidence(review, "rescan", "coverage")
    report.unresolved(review, "coverage")
    check_states(plan, states, review, report)
    actual = mapping(review["assets"], "observed assets")
    report.compare(plan["assets"], actual, "assets")
    verified = Counter()
    for name, expected in plan["assets"].items():
        if name not in actual:
            continue
        item = mapping(actual[name], name)
        if item.get("action") != expected["action"]:
            report.errors.append(f"{name}: expected {expected['action']}, got {item.get('action')}")
        elif not filled(item.get("evidence")):
            report.missing.append(f"{name}: missing evidence")
        else:
            verified[expected["action"]] += 1
    report.summary.append(f"Asset records: {sum(verified.values())}/{len(plan['assets'])} {dict(verified)}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("coverage", type=Path, nargs="?")
    parser.add_argument("--build")
    args = parser.parse_args()
    try:
        review = load(args.coverage) if args.coverage else None
        require(not args.coverage or isinstance(review, dict), "invalid coverage object")
        result = audit(load(args.inventory), review, args.build)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Invalid UI data: {exc}", file=sys.stderr)
        return 2
    for line in result.summary:
        print(line)
    for issue in result.errors:
        print("FAIL", issue)
    for issue in result.missing:
        print("UNVERIFIED", issue)
    if not result.code:
        print("COVERAGE MATCH (declared evidence only)" if args.coverage
              else "INVENTORY VALID (implementation not checked)")
    return result.code


if __name__ == "__main__":
    sys.exit(main())
