"""Shared text ingress evidence regressions; no real peer, provider or hardware."""
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from friday.agent import specialist_result_reads
from friday.routing.specialist_semantic_planner import owner_specialist_read_authorized


class Model:
    def __init__(self, disposition="read"):
        self.disposition = disposition

    def generate(self, messages, tools):
        assert tools == []
        return SimpleNamespace(content=json.dumps({
            "disposition": self.disposition,
            "operations": [{"capability_id": "stratex.demo_snapshot", "arguments": {}}]
            if self.disposition == "read" else [],
        }), tool_calls=[])


def test_real_chat_ingress_routes_owner_natural_read_without_generic_dispatch():
    from friday.api import server
    calls = []
    real = httpx.AsyncClient
    def handler(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(404, json={})
    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=Model())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                                   json={"message": "what is the current stratex balance"})
        assert response.status_code == 200, response.text
        assert "HTTP 404" in response.json()["reply"]
        assert response.json()["metadata"]["semantic_disposition"] == "read"
        assert response.json()["metadata"]["action_authorized"] is False
        assert calls == [("GET", "/v1/friday/supervision/demo-snapshot")]
        assert "no-store" in response.headers["cache-control"]
        assert owner_specialist_read_authorized.get() is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_keyless_control_token_never_establishes_private_semantic_owner_context():
    from friday.api import server
    async def inspect_scope(*args, **kwargs):
        return {"reply": "fixture", "metadata": {"success": True, "owner": owner_specialist_read_authorized.get()}}
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_reply_public_text_turn", side_effect=inspect_scope), \
             patch.object(server, "execute_command", AsyncMock(side_effect=AssertionError("legacy token cannot enter private dispatch"))):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-control-token":"legacy-fixture"},
                                                   json={"message": "what is the current stratex balance"})
        assert response.status_code == 200
        assert response.json()["metadata"]["owner"] is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_ingress_never_dispatches_model_action_or_ambiguous_plan():
    from friday.api import server
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        for disposition in ("action", "clarify"):
            with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
                 patch.object(server, "_origin_allowed", return_value=True), \
                 patch.object(server, "_control_secret_is_usable", return_value=True), \
                 patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
                 patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
                 patch.object(server, "agent", SimpleNamespace(llm=Model(disposition))), \
                 patch.object(server, "autonomous_controller", SimpleNamespace(detect_agent_directive=lambda *a: (_ for _ in ()).throw(AssertionError("legacy dispatch forbidden")))), \
                 patch.object(server, "fleet_client", object()):
                response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                                       json={"message": "show Stratex balance and buy"})
            assert response.status_code == 200, response.text
            assert response.json()["metadata"]["semantic_disposition"] == disposition
            assert response.json()["metadata"]["action_authorized"] is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_explicit_no_call_veto_precedes_semantic_model():
    from friday.api import server
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    class ForbiddenModel:
        def generate(self, *args, **kwargs):
            raise AssertionError("no-call request reached model")
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=ForbiddenModel())), \
             patch.object(server, "fleet_client", object()):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                                   json={"message": "Show Stratex balance without contacting it."})
        assert response.status_code == 200, response.text
        assert "No task was dispatched" in response.json()["reply"]
        assert response.json()["metadata"]["success"] is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_owner_chat_ingress_preserves_telugu_memory_terms_and_exact_peer_read():
    from friday.api import server
    term = "విడుదల వివరాలు"
    calls = []

    class TeluguPlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition": "read",
                "operations": [{"capability_id": "memora.owner_search", "arguments": {"query": term}}],
            }), tool_calls=[])

    def handler(req):
        calls.append((req.method, req.url.path, req.url.params.get("q")))
        assert req.headers.get("X-Agent-Name") == "friday"
        assert req.headers.get("Authorization") == "Bearer fixture"
        return httpx.Response(200, json=[
            {"id":"fixture-memory-id","namespace_id":"fixture-ns","owner_name":"friday","lifecycle_state":"active",
             "content_text":term + " notes","memory_type":"episodic","confidence":0.9,"importance":0.5,
             "created_at":None,"final_score":1.0,"keyword_score":1.0,"semantic_score":0.0,"graph_boost":0.0,
             "match_reasons":["Owner-only lexical read: every query token matched; no semantic retrieval"]},
            {"id":"other-memory-id","namespace_id":"fixture-other","owner_name":"other","lifecycle_state":"active",
             "content_text":term + " must not disclose","memory_type":"episodic","confidence":0.9,"importance":0.5,
             "created_at":None,"final_score":1.0,"keyword_score":1.0,"semantic_score":0.0,"graph_boost":0.0,
             "match_reasons":["Owner-only lexical read: every query token matched; no semantic retrieval"]},
        ])

    real = httpx.AsyncClient
    fleet = SimpleNamespace(memora_url="https://memora.invalid", memora_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=TeluguPlan())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                                   json={"message": "Search Memora for " + term})
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["metadata"]["semantic_disposition"] == "read"
        assert body["metadata"]["confirmed_read_count"] == 0
        assert body["metadata"]["agent_results"]["memora.owner_search"]["partial_evidence"]
        assert body["metadata"]["action_authorized"] is False
        assert term + " notes" in body["reply"]
        assert "must not disclose" not in body["reply"]
        assert calls == [("GET", "/v1/memories/owner-search", term)]
        assert owner_specialist_read_authorized.get() is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_profit_question_does_not_convert_demo_wallet_to_pnl():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    calls = []
    real = httpx.AsyncClient

    def handler(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(200, json={"status": "SUCCESS", "data": {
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
        }})

    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=Model())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            r = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                            json={"message": "How much profit has Stratex made?"})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["metadata"]["confirmed_read_count"] == 1
        assert body["metadata"]["action_authorized"] is False
        assert "wallet balance 100.25 USDT" in body["reply"]
        assert "profit cannot be determined from wallet balance" in body["reply"]
        assert "single Binance Futures venue" in body["reply"]
        assert "Account identity is unverified" in body["reply"]
        assert "Reconciliation unverified" in body["reply"]
        assert calls == [("GET", "/v1/friday/supervision/demo-snapshot")]
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_current_inference_models_never_claims_live_serving():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    at = (now - timedelta(minutes=2)).isoformat()
    calls = []
    real = httpx.AsyncClient
    class CataloguePlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition": "read", "operations": [{"capability_id": "inference.catalogue", "arguments": {}}],
            }), tool_calls=[])
    def handler(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(200, json={"object": "list", "data": [
            {"id": "fixture-model", "kind": "configured_model", "catalogue_evidence": "configured_routing_catalogue",
             "completion_evidence": {"status": "recent_completed_response_observed", "observed_at": at,
                                     "source": "process_local_nonstream_chat_completion", "window_seconds": 21600,
                                     "current_activity": None}},
            {"id": "auto", "kind": "routing_selector"}],
            "metadata": {"catalogue_evidence": "local_configuration", "configured_model_count": 1,
                         "models_with_recent_completed_response": 1, "current_active_model_count": None,
                         "observation_scope": "process_local_nonstream_chat_completion", "observation_window_seconds": 21600}})
    fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=CataloguePlan())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            r = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                            json={"message": "How many Inference models are active now?"})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["metadata"]["confirmed_read_count"] == 1
        assert body["metadata"]["action_authorized"] is False
        assert "1 of 1 configured" in body["reply"]
        assert "fixture-model at " + at in body["reply"]
        assert "Current active model count is unknown" in body["reply"]
        assert calls == [("GET", "/v1/models")]
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_forge_completed_mock_is_not_successful_real_execution():
    from datetime import datetime, timezone
    from friday.api import server
    now = datetime.now(timezone.utc).isoformat()
    calls = []
    real = httpx.AsyncClient
    class ForgePlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition": "read", "operations": [{"capability_id": "forge.stored_tasks", "arguments": {}}],
            }), tool_calls=[])
    def handler(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(200, json={"evidence_scope":"bounded_stored_task_lifecycle",
            "source":"stored_task_records","observed_at":now,"limit":5,"complete_inventory":False,
            "live_execution_verified":False,"records":[{"id":"fixture-task","state":"COMPLETED",
                "archived":False,"updated_at":now,"timestamp_status":"recorded","provider_degradation_status":"recorded"}]})
    fleet = SimpleNamespace(forge_url="https://forge.invalid", forge_key="synthetic-forge-service-key-only-123456789")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=ForgePlan())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            r = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                            json={"message": "Has Forge completed its latest task?"})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["metadata"]["confirmed_read_count"] == 1
        assert body["metadata"]["action_authorized"] is False
        assert "stored COMPLETED" in body["reply"]
        assert "Stored generation degradation recorded" in body["reply"]
        assert "not a complete inventory or live execution proof" in body["reply"]
        assert "not proof of artifact quality or successful real execution" in body["reply"]
        assert calls == [("GET", "/api/v1/tasks/stored-summary")]
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_vyralx_partial_channel_and_historical_ledger_no_latest_short_claim():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    calls = []
    real = httpx.AsyncClient
    class VyralXPlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition": "read", "operations": [{"capability_id":"vyralx.publish_evidence","arguments":{}}],
            }), tool_calls=[])
    def handler(req):
        calls.append((req.method, req.url.path))
        if req.url.path == "/api/analytics/summary":
            return httpx.Response(404)
        if req.url.path == "/api/analytics/channel-current":
            return httpx.Response(200, json={"status":"ok","source":"youtube_data_api_v3",
                "channel_basis":"configured_channel","owner_identity_verified":False,"checked_at":now.isoformat(),
                "public_video_count":9,"channel_view_count":64,"subscriber_count":None,"subscriber_count_hidden":True})
        if req.url.path == "/api/analytics/publish-ledger":
            return httpx.Response(200, json={"source":"stored_publish_jobs","checked_at":now.isoformat(),
                "total_jobs":4,"uploaded_jobs":3,"distinct_uploaded_video_ids":2,"uploaded_public_jobs":2,
                "latest_upload_completed_at":(now-timedelta(days=1)).isoformat(),"current_channel_count_verified":False})
        raise AssertionError("unexpected raw analytics fallback")
    fleet = SimpleNamespace(vyralx_url="https://vyralx.invalid", vyralx_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=VyralXPlan())), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            r = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                                           json={"message":"What are VyralX views and its latest published Short?"})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["metadata"]["confirmed_read_count"] == 0
        assert body["metadata"]["agent_results"]["vyralx.publish_evidence"]["partial_evidence"]
        assert body["metadata"]["action_authorized"] is False
        assert "64 channel views" in body["reply"] and "subscriber count hidden" in body["reply"]
        assert "Stored performance unavailable" in body["reply"]
        assert "3 uploaded jobs" in body["reply"]
        assert "Most recent published Short specifically: unavailable" in body["reply"]
        assert set(calls) == {("GET","/api/analytics/summary"),("GET","/api/analytics/channel-current"),("GET","/api/analytics/publish-ledger")}
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_real_chat_intelx_omitted_claims_remain_partial_stored_evidence():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    calls = []
    real = httpx.AsyncClient
    class IntelXPlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition":"read","operations":[{"capability_id":"intelx.latest_report","arguments":{}}],
            }), tool_calls=[])
    def handler(req):
        calls.append((req.method,req.url.path))
        assert req.headers["Authorization"] == "Bearer fixture-owner"
        return httpx.Response(200,json={"status":"ok","fresh_research":False,"run_id":"fixture-run",
            "objective":"Synthetic report","completed_at":(now-timedelta(hours=1)).isoformat(),"stale":False,
            "age_seconds":3600,"outcome":"ANSWERED","findings":[{"claim_id":"fixture-claim","report_ids":["fixture-report"],
                "statement":"Synthetic claim suggests a trend.","statement_truncated":False,"status":"stored_inference",
                "citation_status":"stored_span_verified","citations":[{"source_id":"fixture-source","title":"Synthetic source",
                    "url":"https://example.org/fixture","quote":"Synthetic quote not for display","quote_truncated":False}]}],
            "sources":[{"id":"fixture-source","title":"Synthetic source","url":"https://example.org/fixture","trust_tier":"STANDARD"}],
            "reasons":["some_stored_claims_have_no_verified_source_references"],"truncated":False})
    fleet = SimpleNamespace(intelx_url="https://intelx.invalid",intelx_key="fixture-regular",intelx_owner_read_key="fixture-owner")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server,"_control_secret",return_value="synthetic-owner-key-123456789"), \
             patch.object(server,"_origin_allowed",return_value=True), \
             patch.object(server,"_control_secret_is_usable",return_value=True), \
             patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server,"_finalize_conversation_entry",AsyncMock()), \
             patch.object(server,"agent",SimpleNamespace(llm=IntelXPlan())), \
             patch.object(server,"fleet_client",fleet), \
             patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
            r = TestClient(server.app).post("/api/chat",headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                                           json={"message":"Show IntelX latest research and its sources."})
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["metadata"]["confirmed_read_count"] == 0
        assert body["metadata"]["agent_results"]["intelx.latest_report"]["partial_evidence"]
        assert body["metadata"]["action_authorized"] is False
        assert "Stored inference (not independently verified fact)" in body["reply"]
        assert "this is a partial report" in body["reply"]
        assert "https://example.org/fixture" in body["reply"]
        assert "Synthetic quote not for display" not in body["reply"]
        assert calls == [("GET","/v1/research/latest")]
    finally:
        server.app.dependency_overrides.pop(control,None)


def test_real_chat_cortex_historical_counts_not_live_health():
    from datetime import datetime, timezone
    from friday.api import server
    calls=[]
    real=httpx.AsyncClient
    class CortexPlan:
        def generate(self,messages,tools):
            assert tools==[]
            return SimpleNamespace(content=json.dumps({"disposition":"read","operations":[
                {"capability_id":"cortex.historical_counts","arguments":{}}]}),tool_calls=[])
    def handler(req):
        calls.append((req.method,req.url.path,req.url.query))
        return httpx.Response(200,json={"status":"degraded","uptime_indicator":"unknown","active_incidents":None,
            "active_agents":[{"id":"agent_"+x,"domain":x,"status":"unverified"} for x in ("growth","sales","support","reliability")],
            "recent_errors_24h":None,"total_events_24h":4,"cognitive_loops_today":1,
            "last_checked":datetime.now(timezone.utc).isoformat()})
    fleet=SimpleNamespace(cortex_url="https://cortex.invalid",cortex_key="fixture")
    control=server._require_control_access
    server.app.dependency_overrides[control]=lambda:None
    try:
        with patch.object(server,"_control_secret",return_value="synthetic-owner-key-123456789"), \
             patch.object(server,"_origin_allowed",return_value=True), \
             patch.object(server,"_control_secret_is_usable",return_value=True), \
             patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server,"_finalize_conversation_entry",AsyncMock()), \
             patch.object(server,"agent",SimpleNamespace(llm=CortexPlan())), \
             patch.object(server,"fleet_client",fleet), \
             patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
            r=TestClient(server.app).post("/api/chat",headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                json={"message":"What does Cortex have recorded about yesterday's recent errors and cognitive loops?"})
        assert r.status_code==200,r.text
        body=r.json()
        assert body["metadata"]["confirmed_read_count"]==0
        assert body["metadata"]["agent_results"]["cortex.historical_counts"]["partial_evidence"]
        assert body["metadata"]["action_authorized"] is False
        assert "unavailable recorded error/incident events, 4 total events" in body["reply"]
        assert "Current uptime, unresolved incident count, agent liveness" in body["reply"]
        assert calls==[("GET","/v1/friday/health_summary",b"")]
    finally:
        server.app.dependency_overrides.pop(control,None)


def test_real_chat_futuris_uses_dedicated_owner_read_and_rejects_future_results():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    real = httpx.AsyncClient

    class FuturisPlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition":"read","operations":[{"capability_id":"futuris.latest_result","arguments":{}}],
            }),tool_calls=[])

    for mode in ("valid", "missing_key", "future_resolution", "evaluation_before_resolution", "prediction_outside_range", "boolean_event", "wrong_score"):
        calls = []
        def handler(req):
            calls.append((req.method, req.url.path, req.headers.get("X-API-Key")))
            assert req.method == "GET" and req.headers.get("X-API-Key") == "dedicated-fixture"
            resolved_at = now + timedelta(minutes=10) if mode == "future_resolution" else now - timedelta(minutes=10)
            scored_at = now - timedelta(minutes=20) if mode == "evaluation_before_resolution" else now - timedelta(minutes=5)
            return httpx.Response(200, json={
                "status":"found","selection":"latest_produced_by_as_of","prediction_is_not_authorization":True,
                "executable_commands":[],
                "forecast":{"forecast_id":"fixture-f","target":"synthetic target","as_of":(now-timedelta(hours=1)).isoformat(),
                            "status":"resolved","evidence_class":"synthetic","evidence_class_recorded":True,
                            "data_status":"recorded","prediction":5 if mode=="prediction_outside_range" else 3,
                            "range_lower":2,"range_upper":4,"probability":0.75,
                            "horizon_seconds":3600,"expires_at":now.isoformat()},
                "resolution":{"status":"recorded","forecast_id":"fixture-f","observed_value":4,
                              "event_occurred":1 if mode=="boolean_event" else True,
                              "resolved_at":resolved_at.isoformat()},
                "evaluation":{"status":"recorded","forecast_id":"fixture-f",
                              "abs_error":2 if mode=="wrong_score" else 1,"interval_hit":True,"scored_at":scored_at.isoformat()},
            })
        fleet = SimpleNamespace(futuris_url="https://futuris.invalid", futuris_key="generic-fixture",
                                futuris_owner_read_key="" if mode=="missing_key" else "dedicated-fixture")
        control = server._require_control_access
        server.app.dependency_overrides[control]=lambda: None
        try:
            with patch.object(server,"_control_secret",return_value="synthetic-owner-key-123456789"), \
                 patch.object(server,"_origin_allowed",return_value=True), \
                 patch.object(server,"_control_secret_is_usable",return_value=True), \
                 patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
                 patch.object(server,"_finalize_conversation_entry",AsyncMock()), \
                 patch.object(server,"agent",SimpleNamespace(llm=FuturisPlan())), \
                 patch.object(server,"fleet_client",fleet), \
                 patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
                response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                                                       json={"message":"What was Futuris latest forecast and how did it resolve?"})
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["metadata"]["action_authorized"] is False
            if mode == "valid":
                assert body["metadata"]["confirmed_read_count"] == 1, body
                assert "Recorded outcome: 4" in body["reply"]
            else:
                assert body["metadata"]["confirmed_read_count"] == 0, body
                assert "Recorded outcome: 4" not in body["reply"]
            assert calls == ([] if mode=="missing_key" else [("GET","/v1/friday/forecasts/latest","dedicated-fixture")])
            assert "dedicated-fixture" not in body["reply"] and "generic-fixture" not in body["reply"]
        finally:
            server.app.dependency_overrides.pop(control,None)


def test_real_chat_sentinel_requires_verified_unscoped_timestamp_and_credential():
    from datetime import datetime, timezone, timedelta
    from friday.api import server
    now = datetime.now(timezone.utc)
    key = "synthetic-sentinel-service-read-only-123456789"
    real = httpx.AsyncClient
    class SentinelPlan:
        def generate(self, messages, tools):
            assert tools == []
            return SimpleNamespace(content=json.dumps({
                "disposition": "read", "operations": [{"capability_id": "sentinel.open_findings", "arguments": {}}],
            }), tool_calls=[])
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        for case in ("valid", "naive", "future", "missing_selector", "missing_key", "outage"):
            calls = []
            payload = {"status":"open","source":"oracle","count":3,"assessment_run":False,
                       "task_id":None,"severity":None,"observed_at":now.isoformat()}
            if case == "naive":
                payload["observed_at"] = now.replace(tzinfo=None).isoformat()
            elif case == "future":
                payload["observed_at"] = (now+timedelta(days=1)).isoformat()
            elif case == "missing_selector":
                payload.pop("task_id")
            def handler(req):
                calls.append((req.method, req.url.path))
                assert dict(req.url.params) == {"status":"open"}
                assert req.headers["X-API-Key"] == key
                return httpx.Response(503 if case=="outage" else 200, json=payload)
            fleet = SimpleNamespace(sentinel_url="https://sentinel.invalid", sentinel_key="" if case=="missing_key" else key)
            with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
                 patch.object(server, "_origin_allowed", return_value=True), \
                 patch.object(server, "_control_secret_is_usable", return_value=True), \
                 patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
                 patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
                 patch.object(server, "agent", SimpleNamespace(llm=SentinelPlan())), \
                 patch.object(server, "fleet_client", fleet), \
                 patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
                r = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key": "synthetic-owner-key-123456789"},
                                                json={"message":"How many open security findings has Sentinel recorded?"})
            assert r.status_code == 200, r.text
            body = r.json()
            assert body["metadata"]["confirmed_read_count"] == int(case=="valid")
            assert body["metadata"]["action_authorized"] is False
            assert calls == ([] if case=="missing_key" else [("GET","/api/v1/findings/summary")])
            if case=="valid":
                assert "3 stored open finding(s)" in body["reply"]
                assert "No assessment was run" in body["reply"]
            else:
                assert "stored open finding(s)" not in body["reply"]
                assert "No new task was dispatched" in body["reply"]
    finally:
        server.app.dependency_overrides.pop(control, None)
