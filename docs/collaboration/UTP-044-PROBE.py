"""UTP-044 probe: typed fallback-reason cause discipline (Inference)
plus verified-catalogue router checks.
"""UTP-044 probe: typed fallback-reason cause discipline (Inference).

Run from the repo root:  python3 docs/collaboration/UTP-044-PROBE.py
Imports the route module with a placeholder database URL (no live
database is contacted) and checks the typed-code helper directly:
only an explicit, known ``selection_reason`` speaks for a selection
record, and with no established cause the code is None — never a
fabricated ``provider_fallback`` default. Router checks cover
generator endpoints, forged catalogue refusal, fallback-reason
honesty, padded identity, and degraded 503.
fabricated ``provider_fallback`` default.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

os.environ.setdefault(
    "DATABASE_URL",
    "oracle+oracledb://INFERENCE:placeholder@adb.example.com:1522/?service_name=TEST",
)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Inference"))

from app.api.v1_core_routes import _fallback_reason_code as code  # noqa: E402
from app.inference_runtime.adaptive_router import (  # noqa: E402
    AdaptiveRouter,
    DegradedNoEligibleModel,
    VerifiedCatalogue,
)
from app.inference_runtime.contracts import (  # noqa: E402
    Capability,
    CompletionRequest,
    Message,
    ProviderEndpoint,
)
from app.inference_runtime.health import ProviderHealth  # noqa: E402

CHECKS = [
    ("quarantined reason", code({"selection_reason": "model_quarantined"}), "model_quarantined"),
    (
        "not-in-catalogue reason",
        code({"selection_reason": "requested_model_not_in_catalogue"}),
        "requested_model_not_in_catalogue",
    ),
    ("degraded reason", code({"selection_reason": "provider_degraded"}), "provider_degraded"),
    ("attempt-failed reason", code({"selection_reason": "attempt_failed"}), "attempt_failed"),
    ("string substring establishes nothing", code("xx redirected_from_quarantined yy"), None),
    (
        "dict without reason establishes nothing",
        code({"model": "x", "redirected_from_quarantined": {}}),
        None,
    ),
    ("unknown reason", code({"selection_reason": "something_else"}), None),
    ("none reason", code({"selection_reason": None}), None),
    ("int reason", code({"selection_reason": 42}), None),
    ("no selection no cause", code(None), None),
    ("blank fallback reason", code(None, fallback_reason="   "), None),
    ("degraded attempt", code(None, attempt_failed=True, degraded=True), "provider_degraded"),
    ("outside attempt", code(None, attempt_failed=True, degraded=False), "attempt_failed"),
    ("provider fallback", code(None, fallback_reason="primary down"), "provider_fallback"),
    (
        "selection cause preserved over attempt",
        code({"selection_reason": "model_quarantined"}, attempt_failed=True, degraded=True),
        "model_quarantined",
    ),
]

CAPS = frozenset({Capability.CHAT})
FAST = ProviderEndpoint("stub-fast", "fast-v1", CAPS, base_latency_seconds=0.1)
QUALITY = ProviderEndpoint("stub-quality", "quality-v1", CAPS, base_latency_seconds=1.0)
ROGUE = ProviderEndpoint("rogue", "unverified-v9", CAPS, base_latency_seconds=0.01)
CATALOGUE = VerifiedCatalogue(
    version="utp044-catalogue-v1",
    tiers={"fast": {(FAST.provider, FAST.model)},
           "quality": {(QUALITY.provider, QUALITY.model)}})
SIMPLE = CompletionRequest(model="auto", messages=(Message("user", "hi"),))


def router_checks():
    router = AdaptiveRouter(ProviderHealth())
    d = router.route_catalogued(SIMPLE, (e for e in [FAST, QUALITY, ROGUE]),
                                CATALOGUE, complexity="simple")
    yield "generator endpoints route fast", d.tier == "fast"
    yield "rogue never chosen", d.endpoint.model != "unverified-v9"
    yield "advertised catalogue only", set(CATALOGUE.advertised_models()) == {"fast-v1", "quality-v1"}

    class Forged:
        version = "forged-v9"
        tiers = {"fast": frozenset({(ROGUE.provider, ROGUE.model)})}
    try:
        router.route_catalogued(SIMPLE, [ROGUE], Forged(), complexity="simple")
        yield "forged catalogue refused", False
    except ValueError:
        yield "forged catalogue refused", True

    explicit = CompletionRequest(model="quality-v1",
                                 messages=(Message("user", "hi"),))
    d = router.route_catalogued(explicit, [FAST, QUALITY], CATALOGUE,
                                complexity="simple")
    yield "explicit quality no fallback reason", (
        d.tier == "quality" and d.fallback_reason is None)

    padded = ProviderEndpoint(" stub-fast ", " fast-v1 ", CAPS)
    d = router.route_catalogued(SIMPLE, [padded, QUALITY], CATALOGUE,
                                complexity="simple")
    yield "padded identity normalized", (
        d.tier == "fast" and d.endpoint.provider == "stub-fast")

    nan_ep = ProviderEndpoint("stub-fast", "fast-v1", CAPS,
                              cost_per_1k_input=math.nan)
    d = router.route_catalogued(SIMPLE, [nan_ep, QUALITY], CATALOGUE,
                                complexity="simple")
    yield "nan endpoint never chosen", d.endpoint.model == "quality-v1"

    health = ProviderHealth()
    for _ in range(3):
        health.failure("stub-fast", "down")
        health.failure("stub-quality", "down")
    try:
        AdaptiveRouter(health).route_catalogued(
            SIMPLE, [FAST, QUALITY], CATALOGUE, complexity="simple")
        yield "degraded 503 no fabricated model", False
    except DegradedNoEligibleModel as exc:
        yield "degraded 503 no fabricated model", (
            exc.status_code == 503 and exc.model is None)


def main() -> int:
    failed = 0
    for name, got, want in CHECKS:
        ok = got == want
        failed += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {name}: {got!r} (want {want!r})")
    router = list(router_checks())
    for name, ok in router:
        failed += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    total = len(CHECKS) + len(router)
    print(f"{total - failed}/{total} checks passed")
    print(f"{len(CHECKS) - failed}/{len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
