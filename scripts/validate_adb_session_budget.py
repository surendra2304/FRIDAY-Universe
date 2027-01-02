#!/usr/bin/env python3
"""Validate a proposed Oracle session allocation. No network, credentials, or deployment."""
import argparse
import copy
import json
from pathlib import Path


def strict_int(value, label, *, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def validate(plan):
    if plan.get("schema_version") != 1 or plan.get("status") != "PROPOSED_REVIEW_ONLY":
        raise ValueError("unsupported or non-review manifest")
    # A planning calculator must never serve as a live deployment authorization.
    if plan.get("deployment_allowed") is not False:
        raise ValueError("planning manifest cannot enable deployment")
    if not plan.get("prerequisites"):
        raise ValueError("missing deployment prerequisites")
    capacity = plan["capacity"]
    totals = {target: 0 for target in capacity}
    seen = set()
    if not capacity or not plan.get("pools"):
        raise ValueError("empty allocation")
    for target, limits in capacity.items():
        maximum = strict_int(limits["max_sessions"], f"{target} maximum", minimum=1)
        reserve = strict_int(limits["reserved_sessions"], f"{target} reserve", minimum=4)
        if reserve >= maximum:
            raise ValueError(f"{target} reserve exhausts capacity")
    for pool in plan["pools"]:
        ident = (pool["agent"], pool["role"])
        if not all(isinstance(v, str) and v.strip() for v in ident) or ident in seen:
            raise ValueError("invalid or duplicate pool identity")
        seen.add(ident)
        target = pool["target"]
        if target not in capacity:
            raise ValueError(f"{ident}: unclassified target")
        replicas = strict_int(pool["processes"], "process count", minimum=1)
        engines = strict_int(pool["pools_per_process"], "logical pool count", minimum=1)
        retained = strict_int(pool["pool_size"], "pool size", minimum=1)
        overflow = strict_int(pool["max_overflow"], "overflow")
        timeout = strict_int(pool["checkout_timeout_seconds"], "checkout timeout", minimum=1)
        if timeout > 15:
            raise ValueError(f"{ident}: unbounded checkout policy")
        totals[target] += replicas * engines * (retained + overflow)
    for target, count in totals.items():
        limit = capacity[target]
        if count + limit["reserved_sessions"] > limit["max_sessions"]:
            raise ValueError(f"{target}: {count} planned sessions exceed capacity after reserve")
    return totals


def self_test(plan):
    expected = validate(plan)
    assert expected == {"FRIDAYCORE": 23, "RESEARCH_ADB": 16}
    cases = [
        ("unbounded overflow", lambda p: p["pools"][0].update(max_overflow=-1)),
        ("zero means no pool cap", lambda p: p["pools"][0].update(pool_size=0)),
        ("extra workers exhaust reserve", lambda p: p["pools"][0].update(processes=99)),
        ("extra engines exhaust reserve", lambda p: p["pools"][0].update(pools_per_process=99)),
        ("duplicate store", lambda p: p["pools"].append(copy.deepcopy(p["pools"][0]))),
        ("unknown target", lambda p: p["pools"][0].update(target="UNVERIFIED")),
        ("invalid reserve", lambda p: p["capacity"]["FRIDAYCORE"].update(reserved_sessions=0)),
        ("unbounded wait", lambda p: p["pools"][0].update(checkout_timeout_seconds=999)),
        ("invalid boolean", lambda p: p["pools"][0].update(processes=True)),
        ("arithmetic must not authorize deploy", lambda p: p.update(deployment_allowed=True)),
    ]
    for label, mutate in cases:
        bad = copy.deepcopy(plan)
        mutate(bad)
        try:
            validate(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted unsafe case: {label}")
    return 1 + len(cases)


def main():
    default = Path(__file__).resolve().parents[1] / "docs/operations/adb_session_budget_plan.json"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, nargs="?", default=default)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    plan = json.loads(args.manifest.read_text())
    totals = validate(plan)
    print(json.dumps({"planned_session_ceiling": totals, "deployment_allowed": False}, sort_keys=True))
    if args.self_test:
        print(f"{self_test(plan)} offline checks passed")


if __name__ == "__main__":
    main()
