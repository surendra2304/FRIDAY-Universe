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


def _req(model="auto", caps=CAPS):
    return CompletionRequest(model=model, messages=(Message("user", "hi"),),
                             capabilities=caps)


def test_generator_endpoints_materialized_once():
    router = AdaptiveRouter(ProviderHealth())
    d = router.route_catalogued(SIMPLE, (e for e in ENDPOINTS), CATALOGUE,
                                complexity="simple")
    assert d.tier == "fast"
    health = ProviderHealth()
    for _ in range(3):
        health.failure("stub-fast", "down")
        health.failure("stub-fast2", "down")
    d = AdaptiveRouter(health).route_catalogued(
        SIMPLE, (e for e in ENDPOINTS), CATALOGUE, complexity="simple")
    assert d.tier == "quality" and d.fallback_reason == "preferred_unavailable"


def test_forged_catalogue_refused():
    class Forged:
        version = "forged-v9"
        tiers = {"fast": frozenset({(ROGUE.provider, ROGUE.model)})}
    router = AdaptiveRouter(ProviderHealth())
    with pytest.raises(ValueError):
        router.route_catalogued(SIMPLE, ENDPOINTS, Forged(), complexity="simple")
    tampered = VerifiedCatalogue(version="v1", tiers={"fast": {("p", "m")}})
    object.__setattr__(tampered, "tiers",
                       {"fast": frozenset({(ROGUE.provider, ROGUE.model)})})
    with pytest.raises(ValueError):
        router.route_catalogued(SIMPLE, ENDPOINTS, tampered, complexity="simple")


def test_identity_bounded_and_clean():
    for kwargs in ({"version": "\ud800", "tiers": {}},
                   {"version": "v" * 1_000_000, "tiers": {}},
                   {"version": "v", "tiers": {"fast": {("\ud800", "m")}}},
                   {"version": "v", "tiers": {"fast": {("p", "m" * 1000)}}},
                   {"version": "v", "tiers": {"fast": {("p", "m"), ("p",)}}},
                   {"version": "v", "tiers": {"fast": [("p", "m")] * 5000}}):
        with pytest.raises(ValueError):
            VerifiedCatalogue(**kwargs)


def test_malformed_containers_typed():
    class Hostile(dict):
        def items(self):
            raise RuntimeError("caller-secret-text")
    with pytest.raises(ValueError) as exc:
        VerifiedCatalogue(version="v", tiers=Hostile())
    assert "caller-secret-text" not in str(exc.value)
    router = AdaptiveRouter(ProviderHealth())
    for endpoints in ([{"provider": "stub-fast"}], ["junk"], None, "fast"):
        with pytest.raises(ValueError):
            router.route_catalogued(SIMPLE, endpoints, CATALOGUE,
                                    complexity="simple")
    assert CATALOGUE.contains(None) is False
    assert CATALOGUE.contains(FAST) is True
    assert CATALOGUE.contains(ROGUE) is False


def test_scoring_numbers_validated():
    import math
    router = AdaptiveRouter(ProviderHealth())
    huge = ProviderEndpoint("stub-fast", "fast-v1", CAPS,
                            cost_per_1k_input=10 ** 400)
    with pytest.raises(ValueError):
        router.score(huge, 1)
    nan_ep = ProviderEndpoint("stub-fast", "fast-v1", CAPS,
                              cost_per_1k_input=math.nan)
    d = router.route_catalogued(SIMPLE, [nan_ep, QUALITY], CATALOGUE,
                                complexity="simple")
    assert d.endpoint.model == "quality-v1"
    inf_ep = ProviderEndpoint("stub-fast", "fast-v1", CAPS,
                              base_latency_seconds=math.inf)
    with pytest.raises(DegradedNoEligibleModel):
        router.route_catalogued(SIMPLE, [inf_ep], CATALOGUE, complexity="simple")


def test_fallback_reason_only_for_unavailability():
    router = AdaptiveRouter(ProviderHealth())
    d = router.route_catalogued(_req(model="quality-v1"), ENDPOINTS, CATALOGUE,
                                complexity="simple")
    assert d.tier == "quality" and d.fallback_reason is None
    vision = frozenset({Capability.CHAT, Capability.VISION})
    quality_vision = ProviderEndpoint("stub-quality", "quality-v1", vision)
    d = router.route_catalogued(_req(caps=vision), [FAST, quality_vision],
                                CATALOGUE, complexity="simple")
    assert d.tier == "quality" and d.fallback_reason is None


def test_padded_endpoint_identity_normalized():
    router = AdaptiveRouter(ProviderHealth())
    padded = ProviderEndpoint(" stub-fast ", " fast-v1 ", CAPS,
                              base_latency_seconds=0.1)
    d = router.route_catalogued(SIMPLE, [padded, QUALITY], CATALOGUE,
                                complexity="simple")
    assert d.tier == "fast"
    assert (d.endpoint.provider, d.endpoint.model) == ("stub-fast", "fast-v1")
    assert d.fallback_reason is None


def test_muse11_residual_variants():
    from app.inference_runtime.adaptive_router import _clean_identity
    for bad in ("akia123", "aiza123", "sk-ab1"):
        assert _clean_identity(bad) is None
    assert _clean_identity("secretary-1") == "secretary-1"
