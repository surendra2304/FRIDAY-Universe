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
                            futuris_url="https://futuris.test", futuris_key="fixture", futuris_owner_read_key="dedicated-fixture")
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
    assert len(catalogue) == 11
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
        "evidence_source": "binance_demo_authenticated_account",
        "evidence_scope": "single_venue_usdt_wallet_and_open_position_count",
        "venues": ["binance_futures"], "demo_venues": ["binance_futures"],
        "account_identity_verified": False,
        "demo_attested": True, "live_trading_enabled": False,
        "live_money_permanently_blocked": True, "trading_mode": "DEMO",
        "observed_at": (now - timedelta(seconds=5)).isoformat(),
        "published_at": now.isoformat(), "balance": 100.25,
        "open_positions_count": 1, "currency_basis": "USDT",
        "legacy_headline_count": 7, "scorecard": {"status": "UNAVAILABLE"},
        "ledger": {"status": "UNAVAILABLE"},
        "reconciliation": {"status":"UNVERIFIED","scorecard_count_status":"UNAVAILABLE",
                           "scorecard_comparison_scope":"POSITION_COUNT_ONLY","legacy_headline_count_status":"COUNT_MISMATCH",
                           "legacy_same_observation_verified":False,"ledger_status":"UNAVAILABLE",
                           "position_identity_verified":False,"wallet_ledger_reconciled":False},
    }}


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["producer", "matched", "mismatch", "tiny_wallet", "legacy_matches", "legacy_none", "wrong_currency", "stale", "future", "wrong_source", "live_money", "bad_scorecard", "missing_observation", "legacy_dto", "wrong_evidence_source", "wrong_scope", "mixed_venue", "different_demo_venue", "identity_claim", "missing_identity", "missing_reconciliation", "bad_reconciliation_status", "bad_scorecard_scope", "bad_legacy_status", "bad_ledger_status", "same_observation_claim", "position_claim", "wallet_reconciled_claim", "unavailable_with_count"])
async def test_stratex_typed_snapshot_scope_and_freshness(monkeypatch, case):
    now = datetime.now(timezone.utc)
    payload = _stratex_snapshot_fixture(now)
    data = payload["data"]
    if case in {"matched", "mismatch", "bad_scorecard"}:
        data["scorecard"] = {"status": "MATCHED" if case != "mismatch" else "COUNT_MISMATCH",
                             "position_rows_count": 2 if case != "matched" else 1,
                             "observed_at": now.isoformat()}
        data["ledger"] = {"status": "AVAILABLE", "fill_count": 4, "as_of": now.isoformat()}
        data["reconciliation"].update(scorecard_count_status=data["scorecard"]["status"],ledger_status="AVAILABLE")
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
    elif case == "legacy_matches":
        data["legacy_headline_count"] = 1
        data["reconciliation"]["legacy_headline_count_status"] = "MATCHED"
    elif case == "legacy_none":
        data["legacy_headline_count"] = None
        data["reconciliation"]["legacy_headline_count_status"] = "UNAVAILABLE"
    elif case == "legacy_dto":
        for key in ("evidence_source","evidence_scope","venues","demo_venues","account_identity_verified","reconciliation"):
            data.pop(key)
    elif case == "wrong_evidence_source":
        data["evidence_source"] = "configured_venue_only"
    elif case == "wrong_scope":
        data["evidence_scope"] = "all_accounts"
    elif case == "mixed_venue":
        data["venues"].append("other")
    elif case == "different_demo_venue":
        data["demo_venues"] = ["other"]
    elif case == "identity_claim":
        data["account_identity_verified"] = True
    elif case == "missing_identity":
        data.pop("account_identity_verified")
    elif case == "missing_reconciliation":
        data.pop("reconciliation")
    elif case == "bad_reconciliation_status":
        data["reconciliation"]["status"] = "RECONCILED"
    elif case == "bad_scorecard_scope":
        data["reconciliation"]["scorecard_comparison_scope"] = "POSITION_IDENTITY"
    elif case == "bad_legacy_status":
        data["reconciliation"]["legacy_headline_count_status"] = "MATCHED"
    elif case == "bad_ledger_status":
        data["reconciliation"]["ledger_status"] = "AVAILABLE"
    elif case == "same_observation_claim":
        data["reconciliation"]["legacy_same_observation_verified"] = True
    elif case == "position_claim":
        data["reconciliation"]["position_identity_verified"] = True
    elif case == "wallet_reconciled_claim":
        data["reconciliation"]["wallet_ledger_reconciled"] = True
    elif case == "unavailable_with_count":
        data["ledger"]["fill_count"] = 4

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
    if case not in {"producer", "matched", "mismatch", "tiny_wallet", "legacy_matches", "legacy_none"}:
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
    if case == "legacy_matches":
        assert "matches numerically; same-observation identity is not verified" in reply
    elif case == "legacy_none":
        assert "Legacy headline count unavailable" in reply
    else:
        assert "Legacy headline count 7 differs" in reply
    assert "profit cannot be determined from wallet balance" in reply
    assert "authenticated Binance demo account evidence" in reply
    assert "single Binance Futures venue" in reply
    assert "Account identity is unverified" in reply
    assert "Reconciliation unverified" in reply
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
@pytest.mark.parametrize("case", ["degraded", "unavailable", "not_recorded", "unverified", "stale_running",
    "empty", "future", "naive", "postdates_summary", "bad_envelope_time", "future_envelope", "legacy",
    "raw_field", "unsupported_worker", "secret_id", "bad_state", "archived", "duplicate", "overflow",
    "bad_scope", "complete_inventory", "live_proof", "bad_limit", "missing_field", "bad_degradation",
    "contradictory_timestamp", "missing_key", "short_key", "outage"])
async def test_forge_list_distinguishes_stored_lifecycle_and_provider_evidence(monkeypatch, case):
    now = datetime.now(timezone.utc)
    row = {"id": "fixture-task", "state": "COMPLETED", "archived": False,
           "updated_at": (now-timedelta(minutes=1)).isoformat(), "timestamp_status": "recorded",
           "provider_degradation_status": "recorded"}
    payload = {"evidence_scope": "bounded_stored_task_lifecycle", "source": "stored_task_records",
        "observed_at": now.isoformat(), "limit": 5, "complete_inventory": False,
        "live_execution_verified": False, "records": [row]}
    if case in {"unavailable", "not_recorded"}:
        row["provider_degradation_status"] = case
    elif case == "unverified":
        row.update(timestamp_status="unverified", updated_at=None)
    elif case == "stale_running":
        row.update(state="RUNNING", updated_at=(now-timedelta(days=2)).isoformat(), provider_degradation_status="not_applicable")
    elif case == "empty":
        payload["records"] = []
    elif case == "future":
        row["updated_at"] = (now+timedelta(days=1)).isoformat()
    elif case == "naive":
        row["updated_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "postdates_summary":
        payload["observed_at"] = (now-timedelta(hours=1)).isoformat()
    elif case == "bad_envelope_time":
        payload["observed_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "future_envelope":
        payload["observed_at"] = (now+timedelta(days=1)).isoformat()
    elif case == "legacy":
        payload = [{"id":"fixture-task", "state":"COMPLETED", "goal":"Do not echo this task goal"}]
    elif case == "raw_field":
        row["goal"] = "Do not echo this task goal"
    elif case == "unsupported_worker":
        row["worker_observation"] = "local runner active"
    elif case == "secret_id":
        row["id"] = "sk-ABCDEFGHIJKLMNOPQRST"
    elif case == "bad_state":
        row["state"] = "VERIFIED_SUCCESS"
    elif case == "archived":
        row["archived"] = True
    elif case == "duplicate":
        payload["records"] = [row, row]
    elif case == "overflow":
        payload["records"] = [{**row, "id":f"task-{i}"} for i in range(6)]
    elif case == "bad_scope":
        payload["evidence_scope"] = "live"
    elif case == "complete_inventory":
        payload["complete_inventory"] = True
    elif case == "live_proof":
        payload["live_execution_verified"] = True
    elif case == "bad_limit":
        payload["limit"] = True
    elif case == "missing_field":
        row.pop("provider_degradation_status")
    elif case == "bad_degradation":
        row["provider_degradation_status"] = "not_applicable"
    elif case == "contradictory_timestamp":
        row["timestamp_status"] = "unverified"
    calls = []
    key = "synthetic-forge-service-key-only-123456789"
    def handler(req):
        calls.append((req.method, req.url.path))
        assert dict(req.url.params) == {"limit":"5"}
        assert req.headers["Authorization"] == "Bearer "+key
        return httpx.Response(404 if case == "outage" else 200, json=payload)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(forge_url="https://forge.invalid",
                            forge_key="" if case=="missing_key" else "fixture" if case=="short_key" else key)
    result = await execute_discovered_read_plan(fleet, {"operations": [op("forge.stored_tasks")]}, owner_read_authorized=True)
    assert calls == ([] if case in {"missing_key","short_key"} else [("GET", "/api/v1/tasks/stored-summary")])
    reply = result["reply"]
    assert "Do not echo" not in reply and key not in reply
    assert "sk-ABCDEFGHIJKLMNOPQRST" not in reply and "local runner active" not in reply
    complete = {"degraded", "not_recorded", "stale_running", "empty"}
    partial = {"unavailable", "unverified"}
    assert result["metadata"]["confirmed_read_count"] == int(case in complete)
    assert result["metadata"]["agent_results"]["forge.stored_tasks"]["partial_evidence"] == (case in partial)
    if case in complete | partial:
        assert "not a complete inventory or live execution proof" in reply
        if case != "empty":
            assert "live worker and progress unverified" in reply
        if case == "degraded":
            assert "generation degradation recorded" in reply
            assert "not proof of artifact quality or successful real execution" in reply
        elif case == "not_recorded":
            assert "not independently verified" in reply
        elif case == "unavailable":
            assert "not a verified clean build" in reply
        elif case == "unverified":
            assert "timestamp unverified" in reply
        elif case == "stale_running":
            assert "historical; older than 24h" in reply
        elif case == "empty":
            assert "No records were returned by this bounded read" in reply
    else:
        assert "No new task was dispatched" in reply
        assert "Task fixture-task" not in reply


def _vyralx_producer_fixture(now):
    checked = now.isoformat()
    summary = {"data_status":"ok","reason":None,"source":"stored_video_metrics",
               "scope":"latest_snapshot_per_distinct_tracked_video_id","channel_totals_verified":False,
               "channel_totals":None,"checked_at":checked,
               "observation_start":(now-timedelta(days=3)).isoformat(),
               "observation_end":(now-timedelta(days=1)).isoformat(),"latest_row_limit":1000,
               "total_videos_tracked":2,"total_views":35,"total_likes":9,"total_comments":1}
    channel = {"status":"ok","reason":None,"source":"youtube_data_api_v3",
               "channel_basis":"configured_channel","owner_identity_verified":False,
               "checked_at":checked,"public_video_count":9,"channel_view_count":64,
               "subscriber_count":1,"subscriber_count_hidden":False}
    ledger = {"source":"stored_publish_jobs","checked_at":checked,"total_jobs":4,"uploaded_jobs":3,
              "distinct_uploaded_video_ids":2,"uploaded_public_jobs":2,
              "latest_upload_completed_at":(now-timedelta(days=1)).isoformat(),
              "current_channel_count_verified":False}
    return summary, channel, ledger


@pytest.mark.asyncio
@pytest.mark.parametrize("case", [
    "valid", "hidden", "tracked_scope", "no_data", "summary_404", "summary_unavailable", "summary_wrong_scope",
    "summary_future", "summary_naive", "summary_stale", "summary_over_limit", "summary_wrong_channel",
    "channel_hidden_conflict", "channel_future", "channel_naive", "channel_stale", "channel_owner_claim",
    "ledger", "ledger_naive_latest", "ledger_future_latest", "ledger_stale_check", "ledger_owner_claim",
])
async def test_vyralx_typed_summary_channel_ledger_are_independent(monkeypatch, case):
    now = datetime.now(timezone.utc)
    summary, channel, ledger = _vyralx_producer_fixture(now)
    summary_code = 200
    if case == "hidden":
        channel.update(subscriber_count=None, subscriber_count_hidden=True)
    elif case == "tracked_scope":
        channel["channel_basis"] = "tracked_video_channel"
    elif case == "no_data":
        summary.update(data_status="no_data", total_videos_tracked=0, total_views=None, total_likes=None,
                       total_comments=None, observation_start=None, observation_end=None)
    elif case == "summary_404":
        summary_code = 404
    elif case == "summary_unavailable":
        summary.update(data_status="unavailable", reason="latest_row_limit_exceeded")
    elif case == "summary_wrong_scope":
        summary["scope"] = "raw_rows"
    elif case == "summary_future":
        summary["observation_end"] = (now+timedelta(days=1)).isoformat()
    elif case == "summary_naive":
        summary["observation_start"] = now.replace(tzinfo=None).isoformat()
    elif case == "summary_stale":
        summary["checked_at"] = (now-timedelta(minutes=6)).isoformat()
    elif case == "summary_over_limit":
        summary["total_videos_tracked"] = 1001
    elif case == "summary_wrong_channel":
        summary["channel_totals_verified"] = True
    elif case == "channel_hidden_conflict":
        channel["subscriber_count_hidden"] = True
    elif case == "channel_future":
        channel["checked_at"] = (now+timedelta(minutes=1)).isoformat()
    elif case == "channel_naive":
        channel["checked_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "channel_stale":
        channel["checked_at"] = (now-timedelta(minutes=6)).isoformat()
    elif case == "channel_owner_claim":
        channel["owner_identity_verified"] = True
    elif case == "ledger_naive_latest":
        ledger["latest_upload_completed_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "ledger_future_latest":
        ledger["latest_upload_completed_at"] = (now+timedelta(days=1)).isoformat()
    elif case == "ledger_stale_check":
        ledger["checked_at"] = (now-timedelta(minutes=6)).isoformat()
    elif case == "ledger_owner_claim":
        ledger["current_channel_count_verified"] = True
    include_ledger = case.startswith("ledger")
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.headers["X-API-Key"] == "fixture"
        assert not req.url.params
        if req.url.path == "/api/analytics/summary":
            return httpx.Response(summary_code, json=summary)
        if req.url.path == "/api/analytics/channel-current":
            return httpx.Response(200, json=channel)
        if req.url.path == "/api/analytics/publish-ledger" and include_ledger:
            return httpx.Response(200, json=ledger)
        raise AssertionError("unexpected raw analytics fallback or mutation")
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(vyralx_url="https://vyralx.invalid", vyralx_key="fixture")
    capability = "vyralx.publish_evidence" if include_ledger else "vyralx.performance"
    result = await execute_discovered_read_plan(fleet, {"operations": [op(capability)]}, owner_read_authorized=True)
    expected = {("GET","/api/analytics/summary"), ("GET","/api/analytics/channel-current")}
    if include_ledger:
        expected.add(("GET","/api/analytics/publish-ledger"))
    assert set(calls) == expected and len(calls) == len(expected)
    reply = result["reply"]
    if case.startswith("summary_"):
        assert "Stored performance unavailable" in reply and "35 views" not in reply
        assert "64 channel views" in reply
    elif case == "no_data":
        assert "not evidence of zero channel views" in reply
        assert "64 channel views" in reply
    else:
        assert "35 views, 9 likes, 1 comments" in reply
    if case.startswith("channel_"):
        assert "Current YouTube channel statistics unavailable" in reply and "64 channel views" not in reply
        assert "35 views" in reply
    else:
        assert "64 channel views" in reply and "Owner identity not verified" in reply
    if case == "hidden":
        assert "subscriber count hidden" in reply and "1 subscribers" not in reply
    if case == "tracked_scope":
        assert "channel inferred from bounded visible tracked video IDs" in reply
    if include_ledger:
        assert "Most recent published Short specifically: unavailable" in reply
        if case in {"ledger_future_latest","ledger_stale_check","ledger_owner_claim"}:
            assert "Stored publish ledger unavailable" in reply
            assert "3 uploaded jobs" not in reply
        else:
            assert "3 uploaded jobs" in reply and "not proof of current channel uploads" in reply
            if case == "ledger_naive_latest":
                assert "latest completion timestamp unverified" in reply
    confirmed = case in {"valid","hidden","tracked_scope","no_data"}
    assert result["metadata"]["confirmed_read_count"] == int(confirmed)
    if not confirmed:
        assert result["metadata"]["agent_results"][capability]["partial_evidence"]


def _memora_owner_fixture(now, content="deployment వివరాలు example"):
    return {"id":"fixture-memory","namespace_id":"fixture-namespace","namespace_path":"memora://fixture/not-for-output",
            "owner_name":"friday","memory_type":"episodic","content_text":content,"confidence":0.9,
            "importance":0.5,"lifecycle_state":"active","created_at":now.isoformat(),
            "final_score":1.0,"semantic_score":0.0,"keyword_score":1.0,"graph_boost":0.0,
            "match_reasons":["Owner-only lexical read: every query token matched; no semantic retrieval"]}


@pytest.mark.asyncio
@pytest.mark.parametrize("case", [
    "valid", "empty", "outage", "wrong_owner", "owner_case", "inactive", "wrong_token", "wrong_vowel",
    "semantic_claim", "bad_score", "bool_score", "missing_reason", "wrong_reason", "tainted", "quarantined",
    "secret_shadow", "missing_timestamp", "naive_timestamp", "future_timestamp", "duplicate", "mixed",
])
async def test_memora_owner_lexical_receipt_is_independently_checked(monkeypatch, case):
    now = datetime.now(timezone.utc)
    query = "deployment వివరాలు"
    row = _memora_owner_fixture(now)
    rows = [row]
    code = 200
    if case == "empty":
        rows = []
    elif case == "outage":
        code = 503
        rows = {"detail":{"reason":"owner_lexical_store_unavailable","private_error":"private fixture detail"}}
    elif case == "wrong_owner":
        row["owner_name"] = "other"
    elif case == "owner_case":
        row["owner_name"] = "FRIDAY"
    elif case == "inactive":
        row["lifecycle_state"] = "superseded"
    elif case == "wrong_token":
        row["content_text"] = "deployments వివరాలు not matching"
    elif case == "wrong_vowel":
        row["content_text"] = "deployment వివరాలూ not matching"
    elif case == "semantic_claim":
        row["semantic_score"] = 0.88
    elif case == "bad_score":
        row["keyword_score"] = 0.5
    elif case == "bool_score":
        row["final_score"] = True
    elif case == "missing_reason":
        row.pop("match_reasons")
    elif case == "wrong_reason":
        row["match_reasons"] = ["hybrid search"]
    elif case == "tainted":
        row["is_tainted"] = True
    elif case == "quarantined":
        row["content_text"] = "[QUARANTINED UNTRUSTED DATA] deployment వివరాలు"
    elif case == "secret_shadow":
        row["content_text"] = "deployment వివరాలు p\u0301assword hidden-value"
    elif case == "missing_timestamp":
        row["created_at"] = None
    elif case == "naive_timestamp":
        row["created_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "future_timestamp":
        row["created_at"] = (now + timedelta(days=1)).isoformat()
    elif case == "duplicate":
        rows.append(dict(row, content_text="deployment వివరాలు duplicate"))
    elif case == "mixed":
        rows.append(dict(row, id="foreign", owner_name="other", content_text="deployment వివరాలు withheld marker"))
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path, req.url.params.get("q")))
        assert req.headers.get("X-Agent-Name") == "friday"
        assert req.headers.get("Authorization") == "Bearer fixture"
        assert req.url.params.get("limit") == "5" and req.url.params.get("min_score") == "0.2"
        return httpx.Response(code, json=rows)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(memora_url="https://memora.invalid", memora_key="fixture")
    result = await execute_discovered_read_plan(fleet, {"operations":[op("memora.owner_search",{"query":query})]},
                                               owner_read_authorized=True)
    assert calls == [("GET","/v1/memories/owner-search",query)]
    reply = result["reply"]
    assert "private fixture detail" not in reply and "not-for-output" not in reply
    assert "hidden-value" not in reply and "withheld marker" not in reply and "duplicate" not in reply
    confirmed = case in {"valid","empty","secret_shadow","missing_timestamp","naive_timestamp"}
    assert result["metadata"]["confirmed_read_count"] == int(confirmed)
    if case == "empty":
        assert "returned no matching records" in reply and "not a store outage" in reply
    elif case == "outage":
        assert "HTTP 503" in reply and "returned no matching records" not in reply
    elif case == "secret_shadow":
        assert "no safe record can be disclosed" in reply
    elif case in {"valid","missing_timestamp","naive_timestamp","duplicate","mixed"}:
        assert "deployment వివరాలు example" in reply
        assert "historical content, not independently verified current facts" in reply
        if case == "valid":
            assert "created " + row["created_at"] in reply
        elif case in {"missing_timestamp","naive_timestamp"}:
            assert "creation timestamp unverified" in reply
        else:
            assert result["metadata"]["agent_results"]["memora.owner_search"]["partial_evidence"]
    else:
        assert "no safe record disclosed" in reply
        assert row["content_text"] not in reply


def _intelx_report_fixture(now):
    return {"status":"ok","fresh_research":False,"run_id":"fixture-run","objective":"Synthetic benchmark",
            "completed_at":(now-timedelta(hours=1)).isoformat(),"stale":False,"age_seconds":3600,"outcome":"ANSWERED",
            "findings":[{"claim_id":"fixture-claim","report_ids":["fixture-report"],"statement":"Synthetic benchmark measured 42 points.",
                         "statement_truncated":False,"status":"source_excerpt","citation_status":"stored_span_verified",
                         "citations":[{"source_id":"fixture-source","title":"Synthetic source","url":"https://example.org/fixture",
                                       "quote":"Synthetic benchmark measured 42 points.","quote_truncated":False}]}],
            "sources":[{"id":"fixture-source","title":"Synthetic source","url":"https://example.org/fixture","trust_tier":"STANDARD"}],
            "reasons":[],"truncated":False}


@pytest.mark.asyncio
@pytest.mark.parametrize("case", [
    "valid","inference","partial_claims","partial_temporal","partial_both","partial_causal","partial_all","partial_causal_stale","truncated_report","truncated_quote","stale","no_evidence","no_causal_evidence","outage",
    "wrong_outcome","future","naive","stale_mismatch","age_mismatch","bad_reason","bad_causal_reason","duplicate_causal_reason","missing_report","bad_span",
    "quote_mismatch","source_mismatch","duplicate_source","blocked_source","credential_url","private_ip","odd_ip","private_domain",
    "title_mismatch","unreferenced_source","no_quote","hidden_statement_link",
])
async def test_intelx_typed_report_scope_and_public_source_receipts(monkeypatch, case):
    now = datetime.now(timezone.utc)
    payload = _intelx_report_fixture(now)
    finding = payload["findings"][0]
    citation = finding["citations"][0]
    code = 200
    if case == "inference":
        finding.update(status="stored_inference",statement="Synthetic benchmark suggests a trend.")
        citation["quote"] = "Synthetic quoted fixture not for display."
    elif case == "partial_claims":
        payload["reasons"] = ["some_stored_claims_have_no_verified_source_references"]
    elif case in {"partial_temporal","partial_both"}:
        payload["reasons"] = ["some_stored_evidence_has_invalid_or_postcompletion_timestamp"]
        if case == "partial_both":
            payload["reasons"].insert(0,"some_stored_claims_have_no_verified_source_references")
    elif case in {"partial_causal","partial_all","partial_causal_stale"}:
        payload["reasons"] = ["some_stored_evidence_has_inconsistent_causal_order"]
        if case == "partial_all":
            payload["reasons"][:0] = ["some_stored_claims_have_no_verified_source_references",
                                      "some_stored_evidence_has_invalid_or_postcompletion_timestamp"]
        elif case == "partial_causal_stale":
            payload.update(status="stale",stale=True,age_seconds=108000,completed_at=(now-timedelta(hours=30)).isoformat(),
                           reasons=["stored_report_older_than_24h","some_stored_evidence_has_inconsistent_causal_order"])
    elif case == "truncated_report":
        payload["truncated"] = True
    elif case == "truncated_quote":
        finding["status"] = "stored_extracted_claim"
        citation.update(quote="q"*1200,quote_truncated=True)
    elif case == "stale":
        payload.update(status="stale",stale=True,age_seconds=108000,completed_at=(now-timedelta(hours=30)).isoformat(),
                       reasons=["stored_report_older_than_24h"])
    elif case in {"no_evidence","no_causal_evidence"}:
        reason = "latest_report_has_no_causally_consistent_evidence" if case=="no_causal_evidence" else "latest_report_has_no_verified_source_references"
        payload.update(status="no_evidence",findings=[],sources=[],reasons=[reason])
    elif case == "outage":
        code = 503
        payload = {"detail":{"status":"unavailable","fresh_research":False,"private":"hidden fixture error"}}
    elif case == "wrong_outcome":
        payload["outcome"] = "CONTRADICTION_DETECTED"
    elif case == "future":
        payload["completed_at"] = (now+timedelta(hours=1)).isoformat()
    elif case == "naive":
        payload["completed_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "stale_mismatch":
        payload["stale"] = True
    elif case == "age_mismatch":
        payload["age_seconds"] = 1
    elif case == "bad_reason":
        payload["reasons"] = ["unknown"]
    elif case == "bad_causal_reason":
        payload["reasons"] = ["some_stored_evidence_has_inconsistent_causal_order","unrecognized"]
    elif case == "duplicate_causal_reason":
        payload["reasons"] = ["some_stored_evidence_has_inconsistent_causal_order"]*2
    elif case == "missing_report":
        finding["report_ids"] = []
    elif case == "bad_span":
        finding["citation_status"] = "unverified"
    elif case == "quote_mismatch":
        citation["quote"] = "Synthetic benchmark measured 100 points."
    elif case == "source_mismatch":
        citation["source_id"] = "different"
    elif case == "duplicate_source":
        payload["sources"].append(dict(payload["sources"][0]))
    elif case == "blocked_source":
        payload["sources"][0]["trust_tier"] = "BLOCKED"
    elif case in {"credential_url","private_ip","odd_ip","private_domain"}:
        url = {"credential_url":"https://example.org/fixture?X-Amz-Signature=hidden-fixture",
               "private_ip":"http://127.0.0.1/private","odd_ip":"http://0x7f.0.0.1/private",
               "private_domain":"https://fixture.internal/path"}[case]
        payload["sources"][0]["url"] = url
        citation["url"] = url
    elif case == "title_mismatch":
        citation["title"] = "Different title"
    elif case == "unreferenced_source":
        payload["sources"].append({"id":"other-source","title":"Other","url":"https://example.org/other","trust_tier":"STANDARD"})
    elif case == "no_quote":
        citation.pop("quote")
    elif case == "hidden_statement_link":
        finding["status"] = "stored_extracted_claim"
        finding["statement"] = "Synthetic benchmark 42 points [unsafe](http://127.0.0.1/private)"
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert req.headers["Authorization"] == "Bearer fixture-owner"
        return httpx.Response(code, json=payload)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    fleet = SimpleNamespace(intelx_url="https://intelx.invalid",intelx_key="fixture-regular",intelx_owner_read_key="fixture-owner")
    result = await execute_discovered_read_plan(fleet, {"operations":[op("intelx.latest_report")]}, owner_read_authorized=True)
    assert calls == [("GET","/v1/research/latest")]
    reply = result["reply"]
    assert "hidden-fixture" not in reply and "hidden fixture error" not in reply
    assert "127.0.0.1" not in reply and "0x7f.0.0.1" not in reply and "fixture.internal" not in reply
    assert "Synthetic quoted fixture not for display" not in reply
    complete = {"valid","inference","stale","hidden_statement_link"}
    partial = {"partial_claims","partial_temporal","partial_both","partial_causal","partial_all","partial_causal_stale","truncated_report","truncated_quote"}
    assert result["metadata"]["confirmed_read_count"] == int(case in complete)
    if case in complete|partial:
        assert "https://example.org/fixture" in reply
        assert "recorded trust tier: STANDARD" in reply
        assert "does not prove semantic entailment" in reply
        assert "links were not revalidated" in reply
        if case == "inference":
            assert "Stored inference (not independently verified fact)" in reply
        elif case == "stale":
            assert "stale/historical" in reply
        elif case in {"partial_claims","partial_temporal","partial_both","partial_causal","partial_all","partial_causal_stale"}:
            assert "this is a partial report" in reply
            if case in {"partial_temporal","partial_both","partial_all"}:
                assert "invalid or post-completion timestamps" in reply
            if case in {"partial_causal","partial_all","partial_causal_stale"}:
                assert "inconsistent causal order and were omitted" in reply
            if case == "partial_causal_stale":
                assert "stale/historical" in reply
        elif case in {"truncated_report","truncated_quote"}:
            assert "not the complete report" in reply
        if case in partial:
            assert result["metadata"]["agent_results"]["intelx.latest_report"]["partial_evidence"]
    elif case == "no_evidence":
        assert "no source-grounded evidence" in reply and "no older report substituted" in reply
    elif case == "no_causal_evidence":
        assert "reports no causally consistent evidence" in reply and "no older report substituted" in reply
        assert "No new task was dispatched" in reply
    elif case == "outage":
        assert "HTTP 503" in reply
    else:
        assert "https://example.org/fixture" not in reply

@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["ok","empty","partial","outage","all_unavailable","legacy","future","naive","bad_count","contradiction","bad_status","live_roster","active_incidents","wrong_receipt"])
async def test_cortex_authorized_historical_count_receipt(monkeypatch, case):
    now = datetime.now(timezone.utc)
    data = {"status":"ok","uptime_indicator":"unknown","active_incidents":None,
            "active_agents":[{"id": "agent_"+x, "domain":x, "status":"unverified"} for x in ("growth","sales","support","reliability")],
            "recent_errors_24h":3,"total_events_24h":4,"cognitive_loops_today":1,"last_checked":now.isoformat()}
    if case == "empty":
        data.update(recent_errors_24h=0,total_events_24h=0,cognitive_loops_today=0)
    elif case == "partial":
        data.update(status="degraded",recent_errors_24h=None)
    elif case == "all_unavailable":
        data.update(status="degraded",recent_errors_24h=None,total_events_24h=None,cognitive_loops_today=None)
    elif case == "legacy":
        data.update(uptime_indicator="healthy",active_incidents=0)
    elif case == "future":
        data["last_checked"]=(now+timedelta(minutes=1)).isoformat()
    elif case == "naive":
        data["last_checked"]=now.replace(tzinfo=None).isoformat()
    elif case == "bad_count":
        data["total_events_24h"]=True
    elif case == "contradiction":
        data["recent_errors_24h"]=5
    elif case == "bad_status":
        data["status"]="degraded"
    elif case == "live_roster":
        data["active_agents"][0]["status"]="active"
    elif case == "active_incidents":
        data["active_incidents"]=3
    calls=[]
    def handler(request):
        calls.append((request.method, request.url.path, request.url.query))
        assert request.headers["X-Friday-Api-Key"]=="fixture"
        return httpx.Response(503) if case=="outage" else httpx.Response(200,json=data)
    actual_client=httpx.AsyncClient
    monkeypatch.setattr(readers.httpx,"AsyncClient",lambda *a,**kw: actual_client(*a,transport=httpx.MockTransport(handler),**kw))
    if case == "wrong_receipt":
        actual_read=readers.reply_single_read
        async def tainted(*a,**kw):
            result=await actual_read(*a,**kw)
            result["metadata"]["http_receipts"][0]["endpoint"]="/v1/friday/properties"
            return result
        monkeypatch.setattr(readers,"reply_single_read",tainted)
    result=await execute_discovered_read_plan(SimpleNamespace(cortex_url="https://cortex.test",cortex_key="fixture"),
        {"operations":[op("cortex.historical_counts")]},owner_read_authorized=True)
    assert calls==[("GET","/v1/friday/health_summary",b"")]
    meta=result["metadata"]["agent_results"]["cortex.historical_counts"]
    assert meta["confirmed"] is (case in {"ok","empty"})
    assert meta["partial_evidence"] is (case=="partial")
    if case in {"ok","empty","partial"}:
        assert "Current uptime, unresolved incident count, agent liveness" in result["reply"]
        assert "No live health probe or new task" in result["reply"]
        assert "peer-authorized tenant scope" in result["reply"]
        assert "recorded error/incident events" in result["reply"]
    if case=="partial":
        assert "unavailable recorded error/incident events, 4 total events" in result["reply"]
    if case=="empty":
        assert "0 recorded error/incident events, 0 total events" in result["reply"]
    if case=="wrong_receipt":
        assert "required GET provenance not verified" in result["reply"]
    if case=="outage":
        assert "HTTP 503" in result["reply"]


def test_cortex_history_has_no_caller_scope_override_and_no_duplicate_peer():
    from friday.agent.specialist_read_contracts import InvalidReadPlan
    assert any(x["capability_id"]=="cortex.historical_counts" for x in discover_read_capabilities())
    for operations in ([op("cortex.historical_counts", {"tenant_id":"other"})],
                       [op("cortex.historical_counts"),op("cortex.property_registry")]):
        with pytest.raises(InvalidReadPlan):
            validate_read_plan({"operations":operations})


@pytest.mark.asyncio
@pytest.mark.parametrize("case", [
    "oracle", "memory", "zero", "offset", "naive", "future", "malformed", "missing_time",
    "missing_selector", "scoped", "extra_field", "wrong_source", "wrong_status", "bool_count",
    "negative_count", "assessment", "missing_key", "short_key", "malformed_key",
    "denied", "unavailable",
])
async def test_sentinel_open_findings_contract_exact_timestamp_and_read_scope(monkeypatch, case):
    now = datetime.now(timezone.utc)
    key = "synthetic-sentinel-service-read-only-123456789"
    payload = {"status": "open", "source": "oracle", "assessment_run": False, "count": 4,
               "task_id": None, "severity": None, "observed_at": now.isoformat()}
    if case == "memory":
        payload["source"] = "memory"
    elif case == "zero":
        payload["count"] = 0
    elif case == "offset":
        payload["observed_at"] = now.astimezone(timezone(timedelta(hours=5, minutes=30))).isoformat()
    elif case == "naive":
        payload["observed_at"] = now.replace(tzinfo=None).isoformat()
    elif case == "future":
        payload["observed_at"] = (now+timedelta(days=1)).isoformat()
    elif case == "malformed":
        payload["observed_at"] = "not-a-timestamp"
    elif case == "missing_time":
        payload.pop("observed_at")
    elif case == "missing_selector":
        payload.pop("severity")
    elif case == "scoped":
        payload["task_id"] = "fixture-task"
    elif case == "extra_field":
        payload["raw_findings"] = ["private synthetic detail"]
    elif case == "wrong_source":
        payload["source"] = "live_scan"
    elif case == "wrong_status":
        payload["status"] = "all"
    elif case == "bool_count":
        payload["count"] = True
    elif case == "negative_count":
        payload["count"] = -1
    elif case == "assessment":
        payload["assessment_run"] = True
    calls = []
    def handler(req):
        calls.append((req.method, req.url.path))
        assert dict(req.url.params) == {"status": "open"}
        assert req.headers["X-API-Key"] == key
        status = 403 if case == "denied" else 503 if case == "unavailable" else 200
        return httpx.Response(status, json=payload)
    real = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
    settings_key = "" if case == "missing_key" else "fixture" if case == "short_key" else key+"\n" if case == "malformed_key" else key
    fleet = SimpleNamespace(sentinel_url="https://sentinel.invalid", sentinel_key=settings_key)
    result = await execute_discovered_read_plan(fleet, {"operations": [op("sentinel.open_findings")]}, owner_read_authorized=True)
    assert calls == ([] if case in {"missing_key", "short_key", "malformed_key"} else [( "GET", "/api/v1/findings/summary")])
    reply = result["reply"]
    status = result["metadata"]["agent_results"]["sentinel.open_findings"]
    confirmed = case in {"oracle", "memory", "zero", "offset"}
    assert result["metadata"]["confirmed_read_count"] == int(confirmed)
    assert status["confirmed"] is confirmed and not status["partial_evidence"]
    assert result["metadata"]["read_only"] is True and result["metadata"]["automatic_retry"] is False
    assert status["request_attempted"] is bool(calls)
    assert len(status["http_receipts"]) == len(calls)
    assert key not in reply and "private synthetic detail" not in reply
    if confirmed:
        assert f"{payload['count']} stored open finding(s)" in reply
        assert now.isoformat() in reply
        assert "No assessment was run" in reply and "zero count is not proof" in reply
        if case == "memory":
            assert "process-local memory (not durable)" in reply
        else:
            assert "Oracle stored records" in reply
    else:
        assert "No new task was dispatched" in reply
        assert "stored open finding(s)" not in reply
        if case in {"denied", "unavailable"}:
            assert f"HTTP {403 if case=='denied' else 503}" in reply


@pytest.mark.asyncio
@pytest.mark.parametrize("case", [
    "ok", "empty", "partial_origin", "duplicate_hidden", "malformed_hidden",
    "legacy", "wrong_storage", "contradictory_owner", "contradictory_health",
    "missing_scope", "bool_count", "count_mismatch", "wrong_provenance", "outage",
])
async def test_cortex_registry_exact_process_local_evidence(monkeypatch, case):
    private_marker = "SYNTHETIC_PRIVATE_POLICY_MUST_NOT_LEAK"
    rows = [{"property_id": f"fixture-{i}", "name": f"Fixture {i}",
             "target_environment": "production", "registry_source": "registered",
             "allowed_domains": [private_marker], "allowed_operations": [private_marker],
             "approval_policy": {"test": private_marker}, "rollback_policy": {}}
            for i in range(6)]
    data = {"evidence_scope": "registry_only", "registry_storage": "process_local",
            "owner_identity_verified": False, "website_ownership_verified": False,
            "live_health_verified": False, "total_properties": len(rows), "properties": rows}
    if case == "empty":
        data.update(properties=[], total_properties=0)
    elif case == "partial_origin":
        rows[-1]["registry_source"] = "unverified"
    elif case == "duplicate_hidden":
        rows[-1]["property_id"] = rows[0]["property_id"]
    elif case == "malformed_hidden":
        rows[-1]["name"] = ""
    elif case == "legacy":
        data = {"total_properties": len(rows), "properties": rows}
    elif case == "wrong_storage":
        data["registry_storage"] = "durable"
    elif case == "contradictory_owner":
        data["owner_identity_verified"] = True
    elif case == "contradictory_health":
        data["live_health_verified"] = True
    elif case == "missing_scope":
        del data["website_ownership_verified"]
    elif case == "bool_count":
        data["total_properties"] = True
    elif case == "count_mismatch":
        data["total_properties"] += 1
    elif case == "wrong_provenance":
        rows[0]["registry_source"] = "owner_verified"
    calls = []
    def handler(request):
        calls.append((request.method, request.url.path, request.url.query))
        assert request.headers["X-Friday-Api-Key"] == "fixture"
        return httpx.Response(503) if case == "outage" else httpx.Response(200, json=data)
    actual_client = httpx.AsyncClient
    monkeypatch.setattr(readers.httpx, "AsyncClient", lambda *a, **kw:
                        actual_client(*a, transport=httpx.MockTransport(handler), **kw))
    result = await execute_discovered_read_plan(
        SimpleNamespace(cortex_url="https://cortex.test", cortex_key="fixture"),
        {"operations": [op("cortex.property_registry")]}, owner_read_authorized=True)
    assert calls == [("GET", "/v1/friday/properties", b"")]
    meta = result["metadata"]["agent_results"]["cortex.property_registry"]
    assert meta["confirmed"] is (case in {"ok", "empty"})
    assert meta["partial_evidence"] is (case == "partial_origin")
    assert private_marker not in result["reply"]
    if case in {"ok", "empty", "partial_origin"}:
        assert "process-local registry" in result["reply"]
        assert "not a durable or complete fleet inventory" in result["reply"]
        assert "No new task was dispatched" in result["reply"]
        assert "fixture-5" not in result["reply"]
    if case == "partial_origin":
        assert "unverified provenance" in result["reply"]
    if case == "empty":
        assert "returned 0 governed properties" in result["reply"]
    if case == "outage":
        assert "HTTP 503" in result["reply"]
