"""Regression for natural read-only Stratex portfolio routing (no venue or task calls)."""
import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest

from friday.agent import specialist_result_reads as reads


@pytest.mark.parametrize("query", [
    "what is the current stratex balance",
    "balance of stratex",
    "Stratex balance?",
    "how much is my Stratex balance",
    "show Stratex portfolio",
    "what are Stratex open positions",
    "show Stratex balance and open positions",
    "Show Stratex balance. Read-only; do not trade.",
])
def test_natural_stratex_reads_use_one_fixed_get(query):
    plan = reads.match_read_plan(query)
    assert plan and plan["allowed"] and plan["peers"] == ["stratex"]
    calls = []
    real = httpx.AsyncClient
    def handle(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(404, json={})
    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="synthetic")
    with patch.object(reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handle), **kw)):
        result = asyncio.run(reads.reply_read_plan(fleet, plan))
    assert calls == [("GET", "/v1/friday/supervision/demo-snapshot")]
    assert result["metadata"]["success"] is False
    assert result["metadata"]["read_only"] is True
    assert result["metadata"]["automatic_retry"] is False
    assert "HTTP 404" in result["reply"]
    assert "No new task was dispatched" in result["reply"]


@pytest.mark.parametrize("query", [
    "show Stratex balance and sell",
    "balance of Stratex and buy",
    "show Stratex balance but change leverage",
    "show Stratex balance and open a position",
    "show Stratex balance then withdraw",
    "tell me Stratex balance and close positions",
    "show Stratex balance without contacting it",
])
def test_mixed_or_no_call_request_fails_closed(query):
    plan = reads.match_read_plan(query)
    assert plan and not plan["allowed"]
    with patch.object(reads.httpx, "AsyncClient", side_effect=AssertionError("no peer requests")):
        result = asyncio.run(reads.reply_read_plan(SimpleNamespace(), plan))
    assert result["metadata"]["success"] is False
    assert "No task was dispatched" in result["reply"]


@pytest.mark.parametrize("query", ["what is Stratex status", "generate a Stratex forecast", "show Sentinel findings"])
def test_unrelated_existing_routes_do_not_change(query):
    assert reads.match_read_plan(query) is None


@pytest.mark.parametrize("case,expect_success", [
    ("valid", True), ("unattested", False), ("currency_missing", False), ("legacy_only", False),
])
def test_natural_balance_never_substitutes_legacy_or_unattested_result(case, expect_success):
    now = datetime.now(timezone.utc).isoformat()
    data = {
        "schema": "stratex.demo_snapshot.v1", "source": "daemon_heartbeat",
        "demo_attested": True, "live_trading_enabled": False, "live_money_permanently_blocked": True,
        "trading_mode": "DEMO", "observed_at": now, "published_at": now,
        "balance": 123.45, "open_positions_count": 2, "currency_basis": "USDT",
        "scorecard": {"status": "UNAVAILABLE"},
    }
    if case == "unattested":
        data["demo_attested"] = False
    elif case == "currency_missing":
        data["currency_basis"] = None
    elif case == "legacy_only":
        data = {"balance": 10093.02}
    calls = []
    real = httpx.AsyncClient
    def handle(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(200, json={"status": "SUCCESS", "data": data})
    plan = reads.match_read_plan("what is the current stratex balance")
    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="synthetic")
    with patch.object(reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handle), **kw)):
        result = asyncio.run(reads.reply_read_plan(fleet, plan))
    assert calls == [("GET", "/v1/friday/supervision/demo-snapshot")]
    assert result["metadata"]["success"] is expect_success
    if expect_success:
        assert "123.45 USDT" in result["reply"]
    else:
        assert "Stored result unavailable" in result["reply"]
        assert "123.45" not in result["reply"] and "10093" not in result["reply"]
