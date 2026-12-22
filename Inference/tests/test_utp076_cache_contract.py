"""UTP-076: template replay cannot bypass requested model and output budget."""
from dataclasses import replace

import pytest

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import Capability, CompletionRequest, CompletionResult, Message, ProviderEndpoint
from app.inference_runtime.gateway import HardenedGateway
from app.inference_runtime.response_cache import TemplateSpec


class FixtureTransport:
    def __init__(self):
        self.calls = []

    async def complete(self, request, endpoint, key):
        self.calls.append((request.model, request.max_tokens))
        tokens = min(request.max_tokens or 12, 12)
        return CompletionResult(
            text=f"{endpoint.model} limit={request.max_tokens}", provider=endpoint.provider,
            model=endpoint.model, latency_seconds=0.01, prompt_tokens=4,
            completion_tokens=tokens, total_tokens=4 + tokens, cost_usd=0.001,
        )


def setup():
    gateway = HardenedGateway(RuntimeConfig(max_retries=0, default_budget_usd=2))
    transport = FixtureTransport()
    for model in ("model-a", "model-b"):
        gateway.register(ProviderEndpoint(
            provider="fixture", model=model, capabilities=frozenset({Capability.CHAT}),
        ), transport)
    gateway.response_cache.register_template(TemplateSpec(
        template_id="summary", invariant_slots=frozenset({"request_id", "model", "max_tokens"}),
    ))
    request = CompletionRequest(
        model="model-a", messages=(Message("user", "summarize"),), temperature=0,
        max_tokens=20, tenant_id="fixture", request_id="r1", cacheable=True,
        template_id="summary", template_slots={"subject": "topic", "request_id": "r1"},
        extra={"trace": "r1"},
    )
    return gateway, transport, request


def changed(request, **kwargs):
    request_id = kwargs.pop("request_id", "r2")
    return replace(request, request_id=request_id, extra={"trace": request_id},
                   template_slots={"subject": "topic", "request_id": request_id}, **kwargs)


@pytest.mark.asyncio
async def test_template_replays_equal_generation_contract_without_extra_spend():
    gateway, transport, request = setup()
    first = await gateway.complete(request)
    remaining = gateway.budget.remaining(request.tenant_id)
    hit = await gateway.complete(changed(request))
    assert first.model == hit.model == "model-a"
    assert hit.cached and hit.completion_tokens == 12
    assert len(transport.calls) == 1 and gateway.budget.remaining(request.tenant_id) == remaining


@pytest.mark.asyncio
async def test_template_different_model_is_not_a_cache_hit():
    gateway, transport, request = setup()
    await gateway.complete(request)
    second = await gateway.complete(changed(request, model="model-b"))
    assert not second.cached and second.model == "model-b"
    assert transport.calls == [("model-a", 20), ("model-b", 20)]


@pytest.mark.asyncio
async def test_template_narrower_and_larger_token_budget_each_miss():
    gateway, transport, request = setup()
    await gateway.complete(request)
    small = await gateway.complete(changed(request, max_tokens=5))
    large = await gateway.complete(changed(request, max_tokens=40, request_id="r3"))
    assert not small.cached and small.completion_tokens == 5
    assert not large.cached and large.text.endswith("40")
    assert transport.calls == [("model-a", 20), ("model-a", 5), ("model-a", 40)]


@pytest.mark.asyncio
@pytest.mark.parametrize("override", [
    {"model": "model-b"}, {"completion_tokens": 999},
    {"completion_tokens": 0}, {"completion_tokens": True},
])
async def test_bad_exact_cached_receipt_is_evicted_and_recomputed(override):
    gateway, transport, request = setup()
    initial = await gateway.complete(request)
    plan = gateway._cache_plan(request)
    # Simulate a malformed old receipt in the real cache exact-match path.
    gateway.response_cache.store(
        namespace=plan["namespace"], payload=plan["payload"],
        context_class=plan["context_class"], context_fingerprint=plan["context_fingerprint"],
        value={**initial.__dict__, **override},
    )
    second = await gateway.complete(request)
    assert not second.cached and second.model == "model-a" and second.completion_tokens == 12
    assert len(transport.calls) == 2
    third = await gateway.complete(request)
    assert third.cached and len(transport.calls) == 2


@pytest.mark.asyncio
async def test_matching_cached_receipt_survives_provider_outage():
    gateway, transport, request = setup()
    await gateway.complete(request)
    for _ in range(4):
        gateway.health.failure("fixture", "fixture unavailable")
    hit = await gateway.complete(request)
    assert hit.cached and hit.model == "model-a" and len(transport.calls) == 1

@pytest.mark.asyncio
async def test_extra_completion_limit_partitions_template_and_blocks_bad_receipt():
    gateway, transport, request = setup()
    await gateway.complete(request)
    limited = replace(changed(request), extra={"max_completion_tokens": 4})
    second = await gateway.complete(limited)
    # A provider may ignore extra generation limits; do not represent its
    # over-budget response as eligible for cache. Actual provider enforcement
    # is outside this replay contract, and must not be faked by relabeling.
    assert not second.cached
    third = await gateway.complete(limited)
    assert not third.cached and len(transport.calls) == 3
