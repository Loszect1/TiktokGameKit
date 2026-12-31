"""Check declared UI layout constraints against normalized geometry from a game."""

import argparse
import json
import math
import sys
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple


class Rect(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float


def number(value, *, nonnegative=False):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    if nonnegative and value < 0:
        raise ValueError("expected a nonnegative number")
    return value


def rectangle(raw):
    if not isinstance(raw, (list, tuple)):
        raise ValueError('expected [x, y, width, height]')
    x, y, width, height = raw
    left, top = number(x), number(y)
    right = number(left + number(width, nonnegative=True))
    bottom = number(top + number(height, nonnegative=True))
    return Rect(left, top, right, bottom)


def check_contains(rule, rects):
    outer = rects[rule["outer"]]
    inner = rects[rule["inner"]]
    left, top, right, bottom = (
        number(value, nonnegative=True) for value in rule["padding"]
    )
    return (
        inner.left >= outer.left + left
        and inner.top >= outer.top + top
        and inner.right <= outer.right - right
        and inner.bottom <= outer.bottom - bottom
    )


def check_separate(rule, rects):
    first = rects[rule["a"]]
    second = rects[rule["b"]]
    if rule["a"] == rule["b"]:
        raise ValueError("separation requires two different rectangles")
    gap = number(rule["gap"], nonnegative=True)
    horizontal = max(first.left - second.right, second.left - first.right)
    vertical = max(first.top - second.bottom, second.top - first.bottom)
    distances = {"x": horizontal, "y": vertical, "either": max(horizontal, vertical)}
    return distances[rule["axis"]] >= gap


def check_min_size(rule, rects):
    rect = rects[rule["rect"]]
    min_width = number(rule["width"], nonnegative=True)
    min_height = number(rule["height"], nonnegative=True)
    return rect.right - rect.left >= min_width and rect.bottom - rect.top >= min_height


CHECKS = {
    "contains": check_contains,
    "separate": check_separate,
    "min_size": check_min_size,
}


def object_fields(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"missing {sorted(missing)}, unexpected {sorted(extra)}")


def names(values):
    if (not isinstance(values, list) or not values
            or any(not isinstance(n, str) or not n.strip() for n in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected a nonempty array of unique names")
    return values


def distance(value):
    return number(value, nonnegative=True)


def validate_plan(plan):
    object_fields(plan, ("states", "viewports", "controls", "zones", "gap"),
                  ("size_tolerance",))
    states = names(plan["states"])
    names(plan["viewports"])
    distance(plan["gap"])
    distance(plan.get("size_tolerance", 0))
    for field in ("controls", "zones"):
        if not isinstance(plan[field], dict):
            raise ValueError(f"{field} must be an object")
    controls = plan["controls"]
    names(list(controls))
    reserved = {"safe"}
    for name, control in controls.items():
        object_fields(control, ("hit",), ("stable", "group"))
        reserved.add(name + ".visual")
        if control["hit"] is not None:
            size = control["hit"]
            if not isinstance(size, list) or len(size) != 2 or min(map(distance, size)) <= 0:
                raise ValueError(f"{name}: hit must be [min_width, min_height] or null")
            reserved.add(name + ".hit")
        if "stable" in control:
            distance(control["stable"])
        if "group" in control:
            names([control["group"]])
    for name, zone in plan["zones"].items():
        names([name])
        object_fields(zone, ("kind",), ("states", "owner"))
        if name in reserved or zone["kind"] not in ("visual", "input", "advisory"):
            raise ValueError(f"{name}: reserved zone name or invalid kind")
        if not set(names(zone.get("states", states))).issubset(states):
            raise ValueError(f"{name}: invalid zone states")
        if "owner" in zone and (zone["kind"] != "input"
                                or zone["owner"] not in controls
                                or controls[zone["owner"]]["hit"] is None):
            raise ValueError(f"{name}: owner must be an interactive control of an input zone")


class Report:
    def __init__(self):
        self.checked = 0
        self.failures = []
        self.warnings = []
        self.missing = []

    def check(self, passed, label, advisory=False):
        self.checked += 1
        if not passed:
            (self.warnings if advisory else self.failures).append(label)

    @property
    def status(self):
        if self.failures:
            return "FAIL"
        if self.missing:
            return "UNVERIFIED"
        return "WARNING" if self.warnings else "PASS"


def dimensions(rect):
    return rect.right - rect.left, rect.bottom - rect.top


def center(rect):
    return (rect.left + rect.right) / 2, (rect.top + rect.bottom) / 2


def check_gameplay(case, rects, plan, history, report):
    label = case["id"]
    zones = {key: zone for key, zone in plan["zones"].items()
             if case["state"] in zone.get("states", plan["states"])}
    required = {"safe", *zones}
    controls = plan["controls"]
    hits = []
    for name, spec in controls.items():
        required.add(name + ".visual")
        if spec["hit"] is not None:
            required.add(name + ".hit")
            hits.append(name + ".hit")
    for key in sorted(required - rects.keys()):
        report.missing.append(f"{label}: missing {key}")
    for key in sorted(rects.keys() - required):
        if key.endswith((".hit", ".visual")):
            report.missing.append(f"{label}: unplanned control geometry {key}")
    for key in sorted(required & rects.keys()):
        if min(dimensions(rects[key])) <= 0:
            raise ValueError(f"{label}: empty rectangle {key}")

    def separate(a, b, gap=0, advisory=False):
        if a in rects and b in rects:
            rule = {"a": a, "b": b, "axis": "either", "gap": gap}
            report.check(check_separate(rule, rects), f"{label}: {a} vs {b}, gap {gap}", advisory)

    groups = {}
    for name, spec in controls.items():
        visual, hit = name + ".visual", name + ".hit"
        keys = [visual]
        if spec["hit"] is not None:
            keys.append(hit)
            if hit in rects:
                width, height = spec["hit"]
                rule = {"rect": hit, "width": width, "height": height}
                report.check(check_min_size(rule, rects), f"{label}: {hit} below {width} x {height}")
        for key in keys:
            if key not in rects:
                continue
            if "safe" in rects:
                rule = {"outer": "safe", "inner": key, "padding": [0] * 4}
                report.check(check_contains(rule, rects), f"{label}: {key} outside safe")
            if "stable" in spec:
                point = center(rects[key])
                samples = history.setdefault((case["viewport"], key), [])
                for other_id, other in samples:
                    drift = max(abs(x - y) for x, y in zip(point, other))
                    report.check(drift <= spec["stable"], f"{label} vs {other_id}: {key} drift {drift}")
                samples.append((label, point))
        if "group" in spec and visual in rects:
            size = dimensions(rects[visual])
            peers = groups.setdefault(spec["group"], [])
            for peer, other in peers:
                delta = max(abs(x - y) for x, y in zip(size, other))
                report.check(delta <= plan.get("size_tolerance", 0),
                             f"{label}: {visual} vs {peer} size delta {delta}", True)
            peers.append((visual, size))
        for zone_id, zone in zones.items():
            if zone["kind"] == "input":
                if hit in keys and zone.get("owner") != name:
                    separate(hit, zone_id)
            else:
                separate(visual, zone_id, advisory=zone["kind"] == "advisory")
    for first, second in combinations(hits, 2):
        separate(first, second, plan["gap"])


def audit(document):
    object_fields(document, ("cases",), ("plan",))
    cases = document["cases"]
    report = Report()
    plan = document.get("plan")
    expected = set()
    if "plan" in document:
        validate_plan(plan)
        expected = set(product(plan["states"], plan["viewports"]))
    if not isinstance(cases, list) or (not cases and plan is None):
        raise ValueError("cases must be an array with measurements or a plan")
    seen, history = set(), {}
    for case in cases:
        fields = ["id", "rects"]
        if plan is not None:
            fields.extend(["state", "viewport"])
        object_fields(case, fields, CHECKS)
        case_id = case["id"]
        names([case_id])
        if case_id in seen:
            raise ValueError("case IDs must be unique")
        seen.add(case_id)
        try:
            rects = {name: rectangle(raw) for name, raw in case["rects"].items()}
            if any(not isinstance(key, str) or not key.strip() for key in rects):
                raise ValueError("expected nonempty rectangle names")
            if plan is not None:
                pair = case["state"], case["viewport"]
                if pair not in expected:
                    raise ValueError(f"duplicate or unexpected state/viewport {pair}")
                expected.remove(pair)
                check_gameplay(case, rects, plan, history, report)
            start = report.checked
            for kind, check in CHECKS.items():
                rules = case.get(kind, [])
                if not isinstance(rules, list):
                    raise ValueError(f"{kind} must be an array")
                for index, rule in enumerate(rules, 1):
                    try:
                        passed = check(rule, rects)
                    except (KeyError, TypeError, ValueError, OverflowError) as error:
                        raise ValueError(f"{kind}[{index}]: {error}") from error
                    report.check(passed, f"{case_id} {kind}[{index}]: {rule}")
            if plan is None and start == report.checked:
                raise ValueError("expected at least one declared check")
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{case_id}: {error}") from error
    for state, viewport in sorted(expected):
        report.missing.append(f"missing case: {state} / {viewport}")
    return report


def verify(document):
    """Preserve the original tuple API. Incomplete planned checks cannot pass."""
    report = audit(document)
    return report.checked, len(document["cases"]), report.failures + report.missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    path = parser.parse_args().measurements
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        report = audit(data)
    except (KeyError, OSError, TypeError, ValueError, OverflowError) as error:
        print(f"Invalid measurements: {error}", file=sys.stderr)
        return 2

    for status, items in (("FAIL", report.failures), ("WARNING", report.warnings),
                          ("UNVERIFIED", report.missing)):
        for item in items:
            print(status, item)
    scope = "planned geometry" if "plan" in data else "declared checks only"
    print(f"{report.status} ({scope}): {report.checked} checks across {len(data['cases'])} cases, "
          f"{len(report.failures)} failed, {len(report.warnings)} warnings, {len(report.missing)} missing.")
    return {"PASS": 0, "WARNING": 0, "FAIL": 1, "UNVERIFIED": 3}[report.status]


if __name__ == "__main__":
    sys.exit(main())
