"""UTP-076: model identity and caller token budget on cached responses.

A true cache hit retains original serving provenance and records cached
status. Different budget/model requests cannot silently reuse
incompatible outputs (including via template match); the provider stub
receives the actual requested bounded limit, never an unreported
default.
"""

from __future__ import annotations

import pytest

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import (
    Capability,
    CompletionRequest,
    CompletionResult,
    Message,
    ProviderEndpoint,
)
from app.inference_runtime.gateway import HardenedGateway
from app.inference_runtime.response_cache import (
    CachePolicy,
    ContextClass,
    SafeResponseCache,
    TemplateSpec,
)


class _Transport:
    """Provider stub recording the exact request it receives."""

    def __init__(self):
        self.calls: list[CompletionRequest] = []

    async def complete(self, request, endpoint, api_key):
        self.calls.append(request)
        return CompletionResult(
            text="answer", provider=endpoint.provider, model=endpoint.model,
            latency_seconds=0.1, total_tokens=2, cost_usd=0.001,
        )

    async def health(self):
        return True


def _gateway(transport: _Transport) -> HardenedGateway:
    gateway = HardenedGateway(
        RuntimeConfig(max_retries=0, request_timeout_seconds=2.0,
                      default_budget_usd=10.0, default_max_tokens=512)
    )
    gateway.register(
        ProviderEndpoint(provider="stub-provider", model="serving-model",
                         capabilities=frozenset({Capability.CHAT})),
        transport,
    )
    gateway.register(
        ProviderEndpoint(provider="stub-provider", model="other-model",
                         capabilities=frozenset({Capability.CHAT})),
        transport,
    )
    gateway.response_cache.register_template(
        TemplateSpec(template_id="summary", version="1",
                     invariant_slots=frozenset({"request_id"}))
    )
    return gateway


def _request(**overrides) -> CompletionRequest:
    values = {
        "model": "serving-model",
        "messages": (Message(role="user", content="hello"),),
        "temperature": 0.0,
        "max_tokens": 37,
        "timeout_seconds": 5.0,
        "tenant_id": "tenant-a",
        "request_id": "r1",
        "cacheable": True,
        "template_id": "summary",
        "template_slots": {"symbol": "X", "request_id": "r1"},
    }
    values.update(overrides)
    return CompletionRequest(**values)


@pytest.mark.asyncio
async def test_true_hit_retains_provenance_and_cached_status():
    transport = _Transport()
    gateway = _gateway(transport)
    first = await gateway.complete(_request())
    assert first.cached is False
    assert transport.calls[0].max_tokens == 37  # actual bounded limit
    second = await gateway.complete(
        _request(request_id="r2",
                 template_slots={"symbol": "X", "request_id": "r2"}))
    assert second.cached is True
    assert second.provider == "stub-provider"
    assert second.model == "serving-model"  # original provenance retained
    assert len(transport.calls) == 1


@pytest.mark.asyncio
async def test_different_budget_cannot_reuse_template_output():
    transport = _Transport()
    gateway = _gateway(transport)
    await gateway.complete(_request())
    other = await gateway.complete(
        _request(max_tokens=99, request_id="r2",
                 template_slots={"symbol": "X", "request_id": "r2"}))
    assert other.cached is False
    assert len(transport.calls) == 2
    assert transport.calls[1].max_tokens == 99


@pytest.mark.asyncio
async def test_different_model_cannot_reuse_template_output():
    transport = _Transport()
    gateway = _gateway(transport)
    await gateway.complete(_request())
    other = await gateway.complete(
        _request(model="other-model", request_id="r2",
                 template_slots={"symbol": "X", "request_id": "r2"}))
    assert other.cached is False
    assert len(transport.calls) == 2


@pytest.mark.asyncio
async def test_unset_budget_is_bounded_and_reported_not_invented():
    transport = _Transport()
    gateway = _gateway(transport)
    await gateway.complete(_request(max_tokens=None, template_id=None,
                                    template_slots=None))
    assert transport.calls[0].max_tokens == 512  # configured bound
    events = [e for e in gateway.trace.events
              if e.event == "token_budget_defaulted"]
    assert len(events) == 1
    assert events[0].data["max_tokens"] == 512


def test_template_key_binds_model_and_budget_at_cache_level():
    cache = SafeResponseCache(CachePolicy())
    cache.register_template(TemplateSpec(
        template_id="t", invariant_slots=frozenset({"request_id"})))
    fp = SafeResponseCache.context_fingerprint({}, None)
    payload = {"model": "model-a", "max_tokens": 37}
    cache.store(namespace="ns", payload=payload,
                value={"text": "A", "provider": "p", "model": "model-a"},
                context_class=ContextClass.PUBLIC, context_fingerprint=fp,
                template_id="t",
                template_slots={"symbol": "X", "request_id": "1"})
    for changed in ({"model": "model-b", "max_tokens": 37},
                    {"model": "model-a", "max_tokens": 99}):
        hit = cache.lookup(namespace="ns", payload=changed,
                           context_class=ContextClass.PUBLIC,
                           context_fingerprint=fp, template_id="t",
                           template_slots={"symbol": "X", "request_id": "2"})
        assert not hit.hit
    same = cache.lookup(namespace="ns", payload=payload,
                        context_class=ContextClass.PUBLIC,
                        context_fingerprint=fp, template_id="t",
                        template_slots={"symbol": "X", "request_id": "2"})
    assert same.hit and same.value["model"] == "model-a"


def test_provenance_typed_gate_present():
    import pathlib
    src = pathlib.Path(__file__).parents[1].joinpath("app/inference_runtime/gateway.py").read_text()
    assert "cached_fields.get" in src


@pytest.mark.asyncio
async def test_m16_default_max_tokens_validated_and_model_cleaned():
    for bad in (True, 512.5, float("nan"), float("inf"), "512", None, 10**400):
        transport = _Transport()
        gateway = _gateway(transport)
        object.__setattr__(gateway.config, "default_max_tokens", bad)
        with pytest.raises(ValueError):
            await gateway.complete(_request(max_tokens=None, template_id=None,
                                            template_slots=None))
        assert transport.calls == []
    transport = _Transport()
    gateway = _gateway(transport)
    result = await gateway.complete(_request(model=" serving-model "))
    assert result.model == "serving-model"


def test_invalid_identity_template_never_hits():
    cache = SafeResponseCache(CachePolicy())
    cache.register_template(TemplateSpec(
        template_id="t", invariant_slots=frozenset({"request_id"})))
    fp = SafeResponseCache.context_fingerprint({}, None)
    cache.store(namespace="ns", payload={},
                value={"text": "A", "provider": "p", "model": "model-a"},
                context_class=ContextClass.PUBLIC, context_fingerprint=fp,
                template_id="t",
                template_slots={"symbol": "X", "request_id": "1"})
    # A present-but-invalid identity never template-hits (and the
    # exact key differs, so no exact hit either).
    hit = cache.lookup(namespace="ns",
                       payload={"model": "bad\ud800", "max_tokens": 37},
                       context_class=ContextClass.PUBLIC,
                       context_fingerprint=fp, template_id="t",
                       template_slots={"symbol": "X", "request_id": "2"})
    assert not hit.hit


@pytest.mark.asyncio
async def test_m16_caller_max_tokens_and_model_bounded():
    for kwargs in ({"max_tokens": 10**400}, {"model": "   "}, {"model": "bad\x00model"}):
        transport = _Transport()
        gateway = _gateway(transport)
        with pytest.raises(ValueError):
            await gateway.complete(_request(**kwargs))
        assert transport.calls == []


def _forge_cached(gateway, **changes):
    for entry in gateway.response_cache._data.values():
        entry.value.update(changes)


@pytest.mark.asyncio
async def test_forged_cached_numeric_fields_evict_and_recompute():
    # Muse 3 verdict 8080490873 residuals: huge usage/cost must not
    # raise OverflowError; bad latency/token fields must not be served.
    for changes in (
        {"usage": {"total": 10 ** 400}},
        {"usage": {f"k{i}": 1 for i in range(1000)}},
        {"cost": 10 ** 400},
        {"cost_usd": 10 ** 400},
        {"cost_usd": -1},
        {"latency_seconds": -5},
        {"latency_seconds": 10 ** 400},
        {"latency_seconds": "fast"},
        {"total_tokens": "2"},
        {"prompt_tokens": -1},
        {"completion_tokens": 10 ** 400},
        {"junk": 1},
    ):
        transport = _Transport()
        gateway = _gateway(transport)
        await gateway.complete(_request())
        _forge_cached(gateway, **changes)
        result = await gateway.complete(
            _request(request_id="r2",
                     template_slots={"symbol": "X", "request_id": "r2"}))
        assert result.cached is False, changes
        assert len(transport.calls) == 2, changes


@pytest.mark.asyncio
async def test_forged_cached_raw_and_fallback_evict_and_recompute():
    for changes in (
        {"raw": {"note": "bad\ud800"}},
        {"raw": {"note": "x" * 200000}},
        {"raw": "junk"},
        {"fallback": "junk"},
        {"cached": "yes"},
        {"finish_reason": "bad\ud800"},
    ):
        transport = _Transport()
        gateway = _gateway(transport)
        await gateway.complete(_request())
        _forge_cached(gateway, **changes)
        result = await gateway.complete(
            _request(request_id="r2",
                     template_slots={"symbol": "X", "request_id": "r2"}))
        assert result.cached is False, changes
        assert len(transport.calls) == 2, changes


@pytest.mark.asyncio
async def test_padded_cached_finish_reason_is_cleaned_on_hit():
    transport = _Transport()
    gateway = _gateway(transport)
    await gateway.complete(_request())
    _forge_cached(gateway, finish_reason="  stop  ")
    result = await gateway.complete(
        _request(request_id="r2",
                 template_slots={"symbol": "X", "request_id": "r2"}))
    assert result.cached is True
    assert result.finish_reason == "stop"
    assert len(transport.calls) == 1



@pytest.mark.asyncio
async def test_m16_credential_separator_variants_evict_and_model_rejected():
    for changes in (
        {"provider": "sk live 12345678"},
        {"finish_reason": "sk-live-12345678"},
        {"raw": {"note": "sk_live_12345678"}},
        {"text": "sk.live.12345678"},
    ):
        transport = _Transport()
        gateway = _gateway(transport)
        await gateway.complete(_request())
        _forge_cached(gateway, **changes)
        result = await gateway.complete(
            _request(request_id="r2",
                     template_slots={"symbol": "X", "request_id": "r2"}))
        assert result.cached is False, changes
        assert len(transport.calls) == 2, changes
    gateway = _gateway(_Transport())
    with pytest.raises(ValueError):
        await gateway.complete(_request(model="sk-live-12345678"))


@pytest.mark.asyncio
async def test_muse3_residual_variants_evict_and_model_rejected():
    for changes in (
        {"provider": "secret-1"}, {"provider": "token-1"},
        {"text": "api key abc123 answer"}, {"text": "password hunter2"},
        {"text": "\u0301\u0301"}, {"finish_reason": "auth-1"},
        {"raw": {"note": "xoxb.123"}},
        {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 1},
    ):
        transport = _Transport(); gateway = _gateway(transport)
        await gateway.complete(_request())
        _forge_cached(gateway, **changes)
        result = await gateway.complete(
            _request(request_id="r2",
                     template_slots={"symbol": "X", "request_id": "r2"}))
        assert result.cached is False, changes
    gateway = _gateway(_Transport())
    with pytest.raises(ValueError):
        await gateway.complete(_request(model="secret-1"))
