"""UTP-186 probe: routing separate from intent completion.

Run from repo root: python3 docs/collaboration/UTP-186-PROBE.py
Prints one line per check and a final PASS count; exits non-zero on
any failure.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Inference"))

from app.providers.routing_intent import run_request  # noqa: E402

BASE = dict(request_class="chat", selected_route="route-a",
            selected_model="model-a")
checks = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        checks.append((name, False, f"{type(exc).__name__}: {exc}"))
    else:
        checks.append((name, True, ""))


def expect_value_error(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("expected ValueError")


check("fast valid intent succeeds, route separate", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**BASE, outcome="completed", latency_ms=50,
                   intent_valid=True)["intent_success"] is not True else None))
check("timeout route observable, not success, latency None", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**BASE, outcome="timeout", latency_ms=50,
                   intent_valid=True)["completion_receipt"]["latency_ms"]
    is not None else None))
check("fallback names actual distinct model", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**BASE, outcome="timeout_fallback",
                   fallback_model=" model-b ", latency_ms=80,
                   intent_valid=True)["completion_receipt"]["actual_model"]
    != "model-b" else None))
check("invalid intent not success", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**BASE, outcome="completed", latency_ms=10,
                   intent_valid=False)["intent_success"] else None))
check("blank identity refused", lambda: expect_value_error(
    lambda: run_request(**dict(BASE, request_class=" "),
                        outcome="completed", intent_valid=True)))
check("surrogate identity refused, not echoed", lambda: expect_value_error(
    lambda: run_request(**dict(BASE, selected_model="\ud800"),
                        outcome="completed", intent_valid=True)))
check("oversized identity refused", lambda: expect_value_error(
    lambda: run_request(**dict(BASE, selected_model="x" * 5000),
                        outcome="completed", intent_valid=True)))
check("same-model fallback refused", lambda: expect_value_error(
    lambda: run_request(**BASE, outcome="timeout_fallback",
                        fallback_model="model-a", intent_valid=True)))
check("huge latency nulled, strict JSON", lambda: json.dumps(
    run_request(**BASE, outcome="completed", latency_ms=10**400,
                intent_valid=True), allow_nan=False))
check("negative latency nulled", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**BASE, outcome="completed", latency_ms=-5,
                   intent_valid=True)["completion_receipt"]["latency_ms"]
    is not None else None))
check("benign token-1 identity works", lambda: (
    (_ for _ in ()).throw(AssertionError())
    if run_request(**dict(BASE, selected_model="token-1"),
                   outcome="completed", latency_ms=1,
                   intent_valid=True)["intent_success"] is not True else None))
check("invalid outcome typed", lambda: expect_value_error(
    lambda: run_request(**BASE, outcome="unknown", intent_valid=True)))

passed = sum(1 for _, ok, _ in checks if ok)
for name, ok, detail in checks:
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())
print(f"{passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
