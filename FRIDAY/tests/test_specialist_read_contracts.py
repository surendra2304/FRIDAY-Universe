"""General planner proposals cannot choose arbitrary execution or invent evidence."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import httpx
import pytest

from friday.agent import specialist_result_reads as readers
from friday.agent.specialist_read_contracts import (
    discover_read_capabilities, execute_discovered_read_plan, validate_read_plan,
)


def op(capability, arguments=None):
    return {"capability_id": capability, "arguments": arguments or {}}


@pytest.mark.asyncio
@pytest.mark.parametrize("operations,authorized", [
    ([op("inference.catalogue")], False),
    ([op("inference.catalogue"), op("unknown")], True),
    ([op("inference.catalogue", {"url": "https://fixture.invalid"})], True),
    ([op("inference.catalogue", {"operation": "write"})], True),
    ([op("memora.owner_search")], True),
    ([op("memora.owner_search", {"query": "api key"})], True),
    ([op("memora.owner_search", {"query": " "})], True),
    ([op("inference.catalogue"), op("inference.catalogue")], True),
    ([op("vyralx.performance"), op("vyralx.publish_evidence")], True),
])
async def test_reject_entire_invalid_plan_before_any_read(monkeypatch, operations, authorized):
    async def forbidden(*args, **kwargs):
        raise AssertionError("invalid plan dispatched a specialist")
    monkeypatch.setattr(readers, "reply_single_read", forbidden)
    result = await execute_discovered_read_plan(
        object(), {"operations": operations}, owner_read_authorized=authorized,
    )
    assert not result["metadata"]["plan_validated"]
    assert not result["metadata"]["success"]
    assert result["metadata"]["agent_results"] == {}


@pytest.mark.asyncio
async def test_exact_readers_return_independent_observations_and_failure(monkeypatch):
    calls = []
    def handler(request):
        calls.append((request.method, request.url.host, request.url.path))
        if request.url.host == "inference.test":
            return httpx.Response(200, json={"data": [{"id": "model-a"}, {"id": "auto"}]})
        return httpx.Response(404)
    actual_client = httpx.AsyncClient
    def mocked_client(*args, **kwargs):
        return actual_client(*args, transport=httpx.MockTransport(handler), **kwargs)
    monkeypatch.setattr(readers.httpx, "AsyncClient", mocked_client)
    fleet = SimpleNamespace(inference_url="https://inference.test", inference_key="fixture",
                            futuris_url="https://futuris.test", futuris_key="fixture")
    result = await execute_discovered_read_plan(fleet, {"operations": [
        op("inference.catalogue"), op("futuris.latest_result"),
    ]}, owner_read_authorized=True)
    assert result["metadata"]["plan_validated"]
    assert result["metadata"]["partial_success"]
    assert result["metadata"]["confirmed_read_count"] == 1
    assert result["metadata"]["agent_results"]["inference.catalogue"]["confirmed"]
    assert not result["metadata"]["agent_results"]["futuris.latest_result"]["confirmed"]
    assert "model-a" in result["reply"] and "HTTP 404" in result["reply"]
    assert set(calls) == {
        ("GET", "inference.test", "/v1/models"),
        ("GET", "futuris.test", "/v1/friday/forecasts/latest"),
    }


@pytest.mark.asyncio
async def test_receipt_without_verified_result_never_counts_as_success(monkeypatch):
    async def misleading(*args, **kwargs):
        return {"reply": "Stored evidence unavailable", "metadata": {
            "success": True, "specialist_result_confirmed": False,
            "http_receipts": [{"method": "GET", "http_status": 200}],
        }}
    monkeypatch.setattr(readers, "reply_single_read", misleading)
    result = await execute_discovered_read_plan(
        object(), {"operations": [op("inference.catalogue")]}, owner_read_authorized=True,
    )
    assert not result["metadata"]["success"]
    assert result["metadata"]["confirmed_read_count"] == 0


def test_discovery_contracts_are_parameterized_and_do_not_grant_authority():
    catalogue = discover_read_capabilities()
    assert len(catalogue) == 10
    assert all(x["effect"] == "read_existing" for x in catalogue)
    assert all(x["arguments"]["additionalProperties"] is False for x in catalogue)
    for term in ("Project notes", "release handoff"):
        validated = validate_read_plan({"operations": [op("memora.owner_search", {"query": term})]})
        assert validated[0].query == term
    assert "http://" not in repr(catalogue) and "https://" not in repr(catalogue)


@pytest.mark.parametrize("term", ["విడుదల వివరాలు", "deployment వివరాలు", "cafe\u0301 notes"])
def test_memory_query_keeps_attached_unicode_marks(term):
    validated = validate_read_plan({"operations": [op("memora.owner_search", {"query": term})]})
    assert validated[0].query == term
    assert readers._memory_query("search Memora for " + term) == term
    assert readers._valid_memory_query(term)


@pytest.mark.parametrize("term", [
    "\u0c3eతెలుగు", "notes \u0301", "🔑 notes", "http://fixture.invalid", "p\u0301assword",
    "d\u0301elete notes", "sk-ABCDEFGHIJKLMNOPQRST", "notes\nquery", ". ,'", "a b c d e f g h i",
    "a" * 65,
])
def test_malformed_or_sensitive_unicode_query_is_rejected(term):
    from friday.agent.specialist_read_contracts import InvalidReadPlan
    assert not readers._valid_memory_query(term)
    with pytest.raises(InvalidReadPlan):
        validate_read_plan({"operations": [op("memora.owner_search", {"query": term})]})


def _stratex_snapshot_fixture(now):
    return {"status": "SUCCESS", "data": {
        "schema": "stratex.demo_snapshot.v1", "source": "daemon_heartbeat",
        "demo_attested": True, "live_trading_enabled": False,
        "live_money_permanently_blocked": True, "trading_mode": "DEMO",
        "observed_at": (now - timedelta(seconds=5)).isoformat(),
        "published_at": now.isoformat(), "balance": 100.25,
        "open_positions_count": 1, "currency_basis": "USDT",
        "legacy_headline_count": 7, "scorecard": {"status": "UNAVAILABLE"},
        "ledger": {"status": "UNAVAILABLE"},
    }}


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["producer", "matched", "mismatch", "tiny_wallet", "wrong_currency", "stale", "future", "wrong_source", "live_money", "bad_scorecard", "missing_observation"])
async def test_stratex_typed_snapshot_scope_and_freshness(monkeypatch, case):
    now = datetime.now(timezone.utc)
    payload = _stratex_snapshot_fixture(now)
    data = payload["data"]
    if case in {"matched", "mismatch", "bad_scorecard"}:
        data["scorecard"] = {"status": "MATCHED" if case != "mismatch" else "COUNT_MISMATCH",
                             "position_rows_count": 2 if case != "matched" else 1,
                             "observed_at": now.isoformat()}
        data["ledger"] = {"status": "AVAILABLE", "fill_count": 4, "as_of": now.isoformat()}
    elif case == "tiny_wallet":
        data["balance"] = 0.000001
    elif case == "wrong_currency":
        data["currency_basis"] = "USD"
    elif case == "stale":
        data["observed_at"] = (now - timedelta(seconds=61)).isoformat()
    elif case == "future":
        data["published_at"] = (now + timedelta(seconds=60)).isoformat()
    elif case == "wrong_source":
        data["source"] = "unverified_cache"
    elif case == "live_money":
        data["live_money_permanently_blocked"] = False
    elif case == "missing_observation":
        data.pop("observed_at")

    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.headers["X-API-Key"] == "fixture"
        return httpx.Response(200, json=payload)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="fixture")
    result = await execute_discovered_read_plan(fleet, {"operations": [op("stratex.demo_snapshot")]},
                                                owner_read_authorized=True)
    assert calls == [("GET", "/v1/friday/supervision/demo-snapshot")]
    if case not in {"producer", "matched", "mismatch", "tiny_wallet"}:
        assert result["metadata"]["confirmed_read_count"] == 0
        assert "wallet balance 100.25" not in result["reply"]
        return
    assert result["metadata"]["confirmed_read_count"] == 1
    reply = result["reply"]
    assert "wallet balance" in reply and "USDT" in reply
    if case == "tiny_wallet":
        assert "wallet balance 1e-06 USDT" in reply
    else:
        assert "wallet balance 100.25 USDT" in reply
    assert "Legacy headline count 7 differs" in reply
    assert "profit cannot be determined from wallet balance" in reply
    assert "does not identify its venues" in reply
    if case in {"matched", "mismatch"}:
        assert "this compares counts only" in reply
        assert "not position identities or verified ledger reconciliation" in reply
        assert "not a profit or reconciliation calculation" in reply


def _inference_catalogue_fixture(now, recent=True):
    window = 21600
    def row(ident, kind="configured_routing_catalogue", observed=False):
        return {"id": ident, "kind": "configured_model", "catalogue_evidence": kind,
                "completion_evidence": {"status": "recent_completed_response_observed" if observed else "unverified",
                    "observed_at": (now - timedelta(minutes=2)).isoformat() if observed else None,
                    "source": "process_local_nonstream_chat_completion",
                    "window_seconds": window, "current_activity": None}}
    return {"object": "list", "data": [
        row("fixture-a", observed=recent), row("fixture-b"),
        row("custom-fixture", "configured_custom_route"), {"id": "auto", "kind": "routing_selector"}],
        "metadata": {"catalogue_evidence": "local_configuration", "configured_model_count": 3,
                     "models_with_recent_completed_response": 1 if recent else 0, "current_active_model_count": None,
                     "observation_scope": "process_local_nonstream_chat_completion", "observation_window_seconds": window}}


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["legacy", "recent", "zero", "stale", "future", "naive", "count", "source", "current_activity", "custom_recent", "duplicate", "missing_metadata", "missing_utc"])
async def test_inference_catalogue_distinguishes_configured_observed_current(monkeypatch, case):
    now = datetime.now(timezone.utc)
    payload = _inference_catalogue_fixture(now, recent=case != "zero")
    evidence = payload["data"][0]["completion_evidence"]
    if case == "legacy":
        payload = {"data": [{"id": "fixture-a"}, {"id": "fixture-b"}, {"id": "auto"}]}
    elif case == "stale":
        evidence["observed_at"] = (now - timedelta(hours=7)).isoformat()
    elif case == "future":
        evidence["observed_at"] = (now + timedelta(minutes=2)).isoformat()
    elif case == "naive":
        evidence["observed_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "count":
        payload["metadata"]["models_with_recent_completed_response"] = 2
    elif case == "source":
        evidence["source"] = "configured_only"
    elif case == "current_activity":
        payload["metadata"]["current_active_model_count"] = 3
    elif case == "custom_recent":
        payload["data"][0]["catalogue_evidence"] = "configured_custom_route"
    elif case == "duplicate":
        payload["data"][1]["id"] = "fixture-a"
    elif case == "missing_metadata":
        payload.pop("metadata")
    elif case == "missing_utc":
        evidence["observed_at"] = None
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.headers.get("X-INFERENCE-API-KEY") == "fixture"
        return httpx.Response(200, json=payload)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="fixture")
    result = await execute_discovered_read_plan(fleet, {"operations": [op("inference.catalogue")]},
                                                owner_read_authorized=True)
    assert calls == [("GET", "/v1/models")]
    reply = result["reply"]
    assert "Current active model count is unknown" in reply
    assert "no provider probe was run" in reply
    if case not in {"legacy", "recent", "zero"}:
        assert result["metadata"]["confirmed_read_count"] == 0
        assert "no observed serving count is asserted" in reply
        assert "Recorded completion timestamps" not in reply
        assert result["metadata"]["agent_results"]["inference.catalogue"]["partial_evidence"]
    else:
        assert result["metadata"]["confirmed_read_count"] == 1
        if case == "legacy":
            assert "Recent completed-response observations are unavailable" in reply
        elif case == "zero":
            assert "0 of 3 configured" in reply
            assert "not evidence of provider outage" in reply
        else:
            assert "1 of 3 configured" in reply
            assert "fixture-a at " + evidence["observed_at"] in reply
            assert "fixture-b at " not in reply
            assert "past 6 hour(s)" in reply


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["degraded", "unknown_provider", "unavailable", "null", "missing", "malformed", "secret_label", "future", "naive", "stale_running", "unsupported_worker"])
async def test_forge_list_distinguishes_stored_lifecycle_and_provider_evidence(monkeypatch, case):
    now = datetime.now(timezone.utc)
    row = {"id": "fixture-task", "goal": "Do not echo this task goal", "state": "COMPLETED",
           "progress_percentage": 100, "project_type": "default", "priority": "normal",
           "created_at": (now - timedelta(days=1)).isoformat(), "updated_at": now.isoformat(),
           "archived": False, "provider_stamp": {"provider": "mock/direct", "providers": ["mock/direct"],
                                                 "generation_degraded": True}}
    if case == "unknown_provider":
        row["provider_stamp"].update(provider="unknown", providers=["unknown"])
    elif case == "unavailable":
        row["provider_stamp"] = {"provider": None, "providers": [], "generation_degraded": None,
                                 "verification_status": "unavailable"}
    elif case == "null":
        row["provider_stamp"] = None
    elif case == "missing":
        row.pop("provider_stamp")
    elif case == "malformed":
        row["provider_stamp"]["providers"] = ["wrong-provider"]
    elif case == "secret_label":
        row["provider_stamp"].update(provider="sk-ABCDEFGHIJKLMNOPQRST", providers=["sk-ABCDEFGHIJKLMNOPQRST"])
    elif case == "future":
        row["updated_at"] = (now + timedelta(days=1)).isoformat()
    elif case == "naive":
        row["updated_at"] = now.replace(tzinfo=None).isoformat()
    elif case in {"stale_running", "unsupported_worker"}:
        row.update(state="RUNNING", updated_at=(now - timedelta(days=2)).isoformat(), provider_stamp=None)
        if case == "unsupported_worker":
            row.update(worker_observation="local_runner_active",
                       worker_observation_scope="this_process_only",
                       worker_observed_at=(now + timedelta(days=1)).isoformat(),
                       execution_evidence={"state": "executing", "source": "process_local_execution_registry"})
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.url.params.get("limit") == "5"
        assert req.url.params.get("include_archived") == "false"
        return httpx.Response(200, json=[row])
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(forge_url="https://forge.invalid", forge_key="fixture")
    result = await execute_discovered_read_plan(fleet, {"operations": [op("forge.stored_tasks")]}, owner_read_authorized=True)
    assert calls == [("GET", "/api/v1/tasks")]
    reply = result["reply"]
    assert "Do not echo" not in reply
    assert "live worker and progress unverified" in reply
    assert "stored " + row["state"] in reply
    assert "sk-ABCDEFGHIJKLMNOPQRST" not in reply
    if case in {"malformed", "secret_label", "future", "naive"}:
        assert result["metadata"]["confirmed_read_count"] == 0
        assert result["metadata"]["agent_results"]["forge.stored_tasks"]["partial_evidence"]
        if case in {"future", "naive"}:
            assert "timestamp unverified" in reply
        else:
            assert "provider labels are unverified" in reply
    else:
        assert result["metadata"]["confirmed_read_count"] == 1
    if case == "degraded":
        assert "generation degradation recorded (provider labels: mock/direct)" in reply
        assert "not proof of artifact quality or successful real execution" in reply
    elif case == "unknown_provider":
        assert "provider labels: unknown" in reply
    elif case == "unavailable":
        assert "evidence unavailable; not a verified clean build" in reply
    elif case in {"null", "missing"}:
        assert "No degraded provider stamp returned" in reply
        assert "not independently verified" in reply
    elif case == "unsupported_worker":
        assert "Unsupported worker fields were not used as proof" in reply
        assert "local runner active" not in reply
