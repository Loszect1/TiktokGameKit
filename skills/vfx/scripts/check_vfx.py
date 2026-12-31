"""Check declared VFX safety, budget and tiering constraints against measured values."""

import argparse
import json
import math
import sys
from pathlib import Path

MAX_FLASHES_PER_SECOND = 3  # WCAG 2.3.1 general rule, applied at any size
LIMIT_KEYS = ("peak_alive_particles", "screen_coverage", "overdraw_layers", "duration_ms")

def number(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name}: expected a finite nonnegative number")
    return value

def boolean(value, name):
    if type(value) is not bool:
        raise ValueError(f"{name}: expected true or false")
    return value

def check_effect(case_id, name, effect, limits, failures):
    if not isinstance(effect, dict):
        raise ValueError(f"{name}: effect must be an object")
    where = f"{case_id} {name}"
    count = 0
    flashes = number(effect["flashes_per_second"], f"{name}.flashes_per_second")
    count += 1
    if flashes > MAX_FLASHES_PER_SECOND:
        failures.append(f"{where}: flashes_per_second {flashes} > {MAX_FLASHES_PER_SECOND}")
    shake = boolean(effect["shake"], f"{name}.shake")
    reduced = boolean(effect["reduced_variant"], f"{name}.reduced_variant")
    count += 1
    if shake and not reduced:
        failures.append(f"{where}: shake without a reduced variant")
    for key, limit in limits.items():
        if key not in effect:
            raise ValueError(f"{name}: limit '{key}' declared but no measurement given")
        count += 1
        value = number(effect[key], f"{name}.{key}")
        if value > limit:
            failures.append(f"{where}: {key} {value} > limit {limit}")
    return count

def check_monotonic(case_id, rule, effects, failures):
    metric = rule["metric"]
    names = rule["effects"]
    if not isinstance(names, list) or len(names) < 2:
        raise ValueError("monotonic.effects must list at least two effects")
    values = []
    for name in names:
        if name not in effects or metric not in effects[name]:
            raise ValueError(f"monotonic: {name} has no '{metric}'")
        values.append(number(effects[name][metric], f"{name}.{metric}"))
    if any(later <= earlier for earlier, later in zip(values, values[1:])):
        failures.append(f"{case_id} monotonic {metric}: {dict(zip(names, values))} must strictly increase")
    return 1

def verify(document):
    cases = document["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty array")
    seen, failures, count = set(), [], 0
    for case in cases:
        case_id = case["id"]
        if not isinstance(case_id, str) or not case_id.strip() or case_id in seen:
            raise ValueError("case IDs must be nonempty and unique")
        seen.add(case_id)
        try:
            unknown = case.keys() - {"id", "limits", "effects", "monotonic"}
            if unknown:
                raise ValueError(f"unknown fields: {', '.join(sorted(unknown))}")
            limits = case.get("limits", {})
            if not isinstance(limits, dict) or limits.keys() - set(LIMIT_KEYS):
                raise ValueError(f"limits may only use: {', '.join(LIMIT_KEYS)}")
            limits = {key: number(value, f"limits.{key}") for key, value in limits.items()}
            effects = case["effects"]
            if not isinstance(effects, dict) or not effects:
                raise ValueError("effects must be a nonempty object")
            for name, effect in effects.items():
                count += check_effect(case_id, name, effect, limits, failures)
            rules = case.get("monotonic", [])
            if not isinstance(rules, list):
                raise ValueError("monotonic must be an array")
            for rule in rules:
                count += check_monotonic(case_id, rule, effects, failures)
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{case_id}: {error!s}") from error
    return count, len(cases), failures

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    path = parser.parse_args().measurements
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        count, cases, failures = verify(data)
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Invalid measurements: {error}", file=sys.stderr)
        return 2
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"Checked {count} declared constraints across {cases} cases; {len(failures)} failed.")
    return int(bool(failures))

if __name__ == "__main__":
    sys.exit(main())
