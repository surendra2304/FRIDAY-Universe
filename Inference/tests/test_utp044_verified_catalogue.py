"""UTP-044: adaptive routing stays inside the verified catalogue."""
import pytest

from app.inference_runtime.adaptive_router import (
    AdaptiveRouter,
    DegradedNoEligibleModel,
    VerifiedCatalogue,
)
from app.inference_runtime.contracts import (
    Capability,
    CompletionRequest,
    Message,
    ProviderEndpoint,
)
from app.inference_runtime.health import ProviderHealth

CAPS = frozenset({Capability.CHAT})
FAST = ProviderEndpoint("stub-fast", "fast-v1", CAPS, base_latency_seconds=0.1)
FAST2 = ProviderEndpoint("stub-fast2", "fast-v2", CAPS, base_latency_seconds=0.2)
QUALITY = ProviderEndpoint("stub-quality", "quality-v1", CAPS, base_latency_seconds=1.0)
ROGUE = ProviderEndpoint("rogue", "unverified-v9", CAPS, base_latency_seconds=0.01)
ENDPOINTS = [FAST, QUALITY, FAST2, ROGUE]
CATALOGUE = VerifiedCatalogue(
    version="utp044-catalogue-v1",
    tiers={"fast": {(FAST.provider, FAST.model), (FAST2.provider, FAST2.model)},
           "quality": {(QUALITY.provider, QUALITY.model)}})
SIMPLE = CompletionRequest(model="auto", messages=(Message("user", "hi"),))
COMPLEX = CompletionRequest(model="auto", messages=(Message("user", "prove"),))


def test_tiers_repetition_and_rogue_excluded():
    router = AdaptiveRouter(ProviderHealth())
    assert set(CATALOGUE.advertised_models()) == {"fast-v1", "fast-v2", "quality-v1"}
    d1 = router.route_catalogued(SIMPLE, ENDPOINTS, CATALOGUE, complexity="simple")
    d2 = router.route_catalogued(SIMPLE, ENDPOINTS, CATALOGUE, complexity="simple")
    d3 = router.route_catalogued(COMPLEX, ENDPOINTS, CATALOGUE, complexity="complex")
    assert d1.tier == "fast" and d1.endpoint.model in {"fast-v1", "fast-v2"}
    assert (d1.endpoint.provider, d1.endpoint.model) == (d2.endpoint.provider, d2.endpoint.model)
    assert d3.tier == "quality" and d3.endpoint.model == "quality-v1"
    assert d1.catalogue_version == "utp044-catalogue-v1"
    assert d1.fallback_reason is None


def test_fallback_typed_reason_and_degraded_503():
    health = ProviderHealth()
    router = AdaptiveRouter(health)
    d1 = router.route_catalogued(SIMPLE, ENDPOINTS, CATALOGUE, complexity="simple")
    for _ in range(3):
        health.failure(d1.endpoint.provider, "down")
    d4 = router.route_catalogued(SIMPLE, ENDPOINTS, CATALOGUE, complexity="simple")
    assert d4.endpoint.model in CATALOGUE.advertised_models()
    assert d4.endpoint.provider != d1.endpoint.provider
    assert d4.fallback_reason == "preferred_unavailable"
    for provider in ("stub-fast", "stub-fast2", "stub-quality"):
        for _ in range(3):
            health.failure(provider, "down")
    with pytest.raises(DegradedNoEligibleModel) as exc:
        router.route_catalogued(SIMPLE, ENDPOINTS, CATALOGUE, complexity="simple")
    assert exc.value.status_code == 503
    assert exc.value.model is None


def test_m16_catalogue_frozen_and_validated():
    import pytest
    catalogue = VerifiedCatalogue(version=" v1 ", tiers={"fast": {("p", "m")}})
    with pytest.raises(TypeError):
        catalogue.tiers["fast"] = frozenset({("rogue", "x")})
    for kwargs in ({"version": "", "tiers": {}},
                   {"version": "v", "tiers": {"fast": "pm"}},
                   {"version": "v", "tiers": {"bogus": set()}}):
        with pytest.raises(ValueError):
            VerifiedCatalogue(**kwargs)


def test_m16_huge_latency_typed():
    import pytest
    router = AdaptiveRouter(ProviderHealth())
    with pytest.raises(ValueError):
        router.record(ENDPOINTS[0], True, 10**400)


def test_m16_rogue_never_routed():
    router = AdaptiveRouter(ProviderHealth())
    for complexity in ("simple", "complex"):
        decision = router.route_catalogued(
            SIMPLE, [ROGUE, FAST], CATALOGUE, complexity=complexity
        )
        assert decision.endpoint.provider != "rogue"
        assert decision.endpoint.model in CATALOGUE.advertised_models()
