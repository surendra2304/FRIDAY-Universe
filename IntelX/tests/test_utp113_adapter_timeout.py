"""UTP-113: configured timeout of the actual research adapter.

Receipt identifies the threshold on the actual instantiated client.
One below-threshold response succeeds with matching data; one
above-threshold fixture yields typed timeout. Config defaults alone
cannot pass: every check uses a non-default configured threshold.
"""

from __future__ import annotations

import asyncio

import httpx
import pytest

from intelx.agents.research_engines import (
    MultiEngineSearch,
    arxiv_engine,
)
from intelx.connectors.search import SearchResult

ATOM = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><title>Paper A</title><summary>Abstract</summary>
  <link rel="alternate" href="https://arxiv.org/abs/1"/></entry>
</feed>"""


@pytest.mark.asyncio
async def test_actual_client_receives_configured_timeout():
    seen = {}

    def handler(request):
        seen["timeout"] = request.extensions.get("timeout")
        return httpx.Response(200, content=ATOM)

    engine = arxiv_engine(transport=httpx.MockTransport(handler), timeout_s=7.5)
    assert engine.timeout_s == 7.5
    results = await engine("quantum", 5)
    assert [r.title for r in results] == ["Paper A"]
    # The instantiated httpx client carried the configured threshold,
    # not the 20s config default or the old hardcoded 30s.
    timeout = seen["timeout"]
    values = timeout.values() if isinstance(timeout, dict) else [timeout]
    assert 7.5 in values


@pytest.mark.asyncio
async def test_below_threshold_succeeds_above_typed_timeout():
    async def fast(query, cap):
        return [SearchResult(url="https://example.test/a", title="A", snippet="s")]

    async def slow(query, cap):
        await asyncio.sleep(0.3)
        return [SearchResult(url="https://example.test/b", title="B", snippet="s")]

    fast.timeout_s = 0.05
    slow.timeout_s = 0.05
    router = MultiEngineSearch(engines={"fast": fast, "slow": slow}, timeout_s=0.05)
    result = await router.search_detailed("quantum")
    receipt = result.to_dict()
    assert receipt["timeout_s"] == 0.05
    assert receipt["engine_timeouts"] == {"fast": 0.05, "slow": 0.05}
    assert [r.title for r in result.results] == ["A"]  # matching data
    assert result.errors["slow"] == "typed_timeout:slow:0.05s"
    assert result.per_engine == {"fast": 1, "slow": 0}


def test_nan_timeout_rejected():
    import pytest
    with pytest.raises(ValueError):
        arxiv_engine(timeout_s=float("nan"))


def test_m16_router_timeout_validated():
    for bad in (float("nan"), float("inf"), True, "5", None, 0, -1, 10**400):
        with pytest.raises(ValueError):
            MultiEngineSearch(engines={}, timeout_s=bad)


@pytest.mark.asyncio
async def test_m16_receipt_snapshot_and_engine_threshold_enforced():
    async def slow(query, cap):
        await asyncio.sleep(0.3)
        return [SearchResult(url="https://example.test/b", title="B", snippet="s")]

    slow.timeout_s = 0.05
    router = MultiEngineSearch(engines={"slow": slow}, timeout_s=5.0)
    slow.timeout_s = 999  # mutation must not rewrite receipt/threshold
    result = await router.search_detailed("quantum")
    assert result.to_dict()["engine_timeouts"] == {"slow": 0.05}
    assert result.errors["slow"] == "typed_timeout:slow:0.05s"


def test_m16_junk_engine_timeout_typed():
    async def fn(query, cap):
        return []

    fn.timeout_s = float("nan")
    with pytest.raises(ValueError):
        MultiEngineSearch(engines={"x": fn}, timeout_s=5.0)


def test_m002_setter_after_defaults_rebuilds_actual_clients():
    # Regression (Muse 002 verdict 6509434740): building defaults at
    # 9.0 then setting router.timeout_s = 1.0 left the actual arXiv
    # client at 9.0 while the receipt said 1.0.
    router = MultiEngineSearch(timeout_s=9.0)
    built = router.engines  # defaults instantiated at 9.0
    assert built["arxiv"].timeout_s == 9.0
    router.timeout_s = 1.0
    assert router.timeout_s == 1.0
    for name in ("arxiv", "pubmed", "semantic_scholar"):
        assert router.engines[name].timeout_s == 1.0, name
    assert router._engine_timeouts == {
        "arxiv": 1.0, "pubmed": 1.0, "semantic_scholar": 1.0}
    # Invalid setter value leaves threshold and clients unchanged.
    with pytest.raises(ValueError):
        router.timeout_s = float("nan")
    assert router.timeout_s == 1.0
    assert router.engines["arxiv"].timeout_s == 1.0


def test_m002_setter_leaves_custom_engine_threshold_honest():
    async def fn(query, cap):
        return []

    fn.timeout_s = 9.0
    router = MultiEngineSearch(engines={"x": fn}, timeout_s=9.0)
    router.timeout_s = 1.0
    # Custom client is not silently rewritten; snapshot stays 9.0 and
    # the effective wait is min(router, engine) = 1.0.
    assert fn.timeout_s == 9.0
    assert router._engine_timeouts == {"x": 9.0}
    assert router.timeout_s == 1.0
