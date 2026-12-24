"""Typed owner specialist reads; fixtures never create real tasks."""
import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from friday.agent import specialist_result_reads as reads

QUERIES = {
    "inference": "Ask Inference for its available model catalogue, count the models and tell me the model names. Read-only; do not change models, settings, or create any tasks.",
    "vyralx": "Ask VyralX for channel metrics and views. Read-only; do not upload anything.",
    "intelx": "Show IntelX's latest research report and its sources. Read-only; do not create research.",
    "futuris": "Tell me Futuris latest completed forecast and resolution. Do not create a forecast.",
}

class TestSpecialistRead(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.fleet = SimpleNamespace(**{f"{p}_url": f"https://{p}.invalid" for p in QUERIES},
                                     **{f"{p}_key": "synthetic" for p in QUERIES})
        self.fleet.intelx_owner_read_key = 'synthetic'
        self.fleet.futuris_owner_read_key = 'dedicated-fixture'
        self.calls = []

    async def invoke(self, peer, payload, status=200):
        real = httpx.AsyncClient
        def handle(request):
            self.calls.append((request.method, request.url.host, request.url.path))
            return httpx.Response(status, json=payload)
        with patch.object(reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handle), **kw)):
            route = reads.match_single_read(QUERIES[peer])
            self.assertEqual(route, (peer, True))
            return await reads.reply_single_read(self.fleet, *route)

    async def test_explicit_response_only_bilingual_greeting(self):
        query = "FRIDAY, reply with a brief greeting in English and Telugu. No tools or specialist actions needed."
        self.assertTrue(reads.match_bilingual_greeting(query))
        self.assertFalse(reads.match_bilingual_greeting(query + " Now create a forecast."))
        reply = reads.bilingual_greeting_reply()
        self.assertIn("Hello", reply["reply"])
        self.assertIn("నమస్తే", reply["reply"])
        self.assertFalse(reply["metadata"]["tool_dispatch"])
        self.assertEqual(self.calls, [])

    async def test_static_interface_inventory_never_invokes_peers(self):
        query = "Explain what Forge, Sentinel and Cortex are each responsible for, and identify their existing read-only status and result interfaces, without invoking or changing anything."
        self.assertTrue(reads.match_static_interfaces(query))
        self.assertFalse(reads.match_static_interfaces("Ask Forge, Sentinel and Cortex to check their status"))
        reply = reads.static_interfaces_reply()
        self.assertIn("GET /api/v1/tasks", reply["reply"])
        self.assertFalse(reply["metadata"]["live_connectivity_verified"])
        self.assertEqual(self.calls, [])

    async def test_model_names_and_count(self):
        answer = await self.invoke("inference", {"data": [{"id":"alpha"},{"id":"auto"},{"id":"beta"},{"id":"alpha"}]})
        self.assertTrue(answer["metadata"]["success"])
        self.assertIn("2 distinct", answer["reply"])
        self.assertIn("alpha, beta", answer["reply"])
        self.assertEqual(self.calls, [("GET","inference.invalid","/v1/models")])

    async def test_vyralx_real_metrics_not_receipt(self):
        from datetime import datetime, timezone, timedelta
        now = datetime.now(timezone.utc)
        ans = await self.invoke("vyralx", {
            "data_status": "ok", "source": "stored_video_metrics", "scope": "latest_snapshot_per_distinct_tracked_video_id",
            "channel_totals_verified": False, "channel_totals": None, "checked_at": now.isoformat(),
            "observation_start": (now - timedelta(days=2)).isoformat(), "observation_end": (now - timedelta(days=1)).isoformat(),
            "latest_row_limit": 1000, "total_videos_tracked": 2, "total_views": 35, "total_likes": 9, "total_comments": 1,
        })
        self.assertIn("35 views, 9 likes, 1 comments", ans["reply"])
        self.assertIn("not an authoritative live", ans["reply"])
        self.assertEqual(set(self.calls), {("GET","vyralx.invalid","/api/analytics/summary"),("GET","vyralx.invalid","/api/analytics/channel-current")})
        self.assertTrue(ans["metadata"]["partial_evidence"])

    async def test_intelx_sources_are_actual_stored_references(self):
        from datetime import datetime, timezone, timedelta
        completed = (datetime.now(timezone.utc)-timedelta(hours=30)).isoformat()
        ans = await self.invoke("intelx", {"status":"stale","fresh_research":False,"run_id":"r1","objective":"Fixture report",
            "completed_at":completed,"stale":True,"age_seconds":108000,"outcome":"ANSWERED",
            "findings":[{"claim_id":"claim","report_ids":["report"],"statement":"Supported fixture","statement_truncated":False,
                "status":"stored_extracted_claim","citation_status":"stored_span_verified","citations":[{"title":"Fixture source",
                    "url":"https://example.org/source","source_id":"src","quote":"Synthetic support fixture","quote_truncated":False}]}],
            "sources":[{"id":"src","title":"Fixture source","url":"https://example.org/source","trust_tier":"STANDARD"}],
            "reasons":["stored_report_older_than_24h"],"truncated":False})
        self.assertTrue(ans["metadata"]["success"])
        self.assertIn("Supported fixture", ans["reply"])
        self.assertIn("https://example.org/source", ans["reply"])
        self.assertIn("stale/historical", ans["reply"])
        self.assertEqual(self.calls, [("GET","intelx.invalid","/v1/research/latest")])

    async def test_futuris_completed_and_resolution_evidence(self):
        payload = {"status":"found","selection":"latest_produced_by_as_of","prediction_is_not_authorization":True,"executable_commands":[],
                   "forecast":{"forecast_id":"f1","target":"fixture","as_of":"2026-12-21T00:00:00Z","status":"resolved","evidence_class":"synthetic","evidence_class_recorded":True,"data_status":"recorded","prediction":3,"range_lower":2,"range_upper":4,"probability":0.75,
                               "horizon_seconds":3600,"expires_at":"2026-12-21T01:00:00Z"},
                   "resolution":{"status":"recorded","forecast_id":"f1","observed_value":4,"event_occurred":True,"resolved_at":"2026-12-21T01:00:00Z"},
                   "evaluation":{"status":"recorded","forecast_id":"f1","abs_error":1,"interval_hit":True,"scored_at":"2026-12-21T01:01:00Z"}}
        ans = await self.invoke("futuris", payload)
        self.assertIn("Recorded outcome: 4", ans["reply"])
        self.assertIn("Absolute error: 1", ans["reply"])
        self.assertIn("synthetic", ans["reply"])
        self.assertEqual(self.calls, [("GET","futuris.invalid","/v1/friday/forecasts/latest")])

    async def test_futuris_inconsistent_forecast_is_unavailable(self):
        ans = await self.invoke("futuris", {"status":"found","selection":"latest_produced_by_as_of","prediction_is_not_authorization":True,"executable_commands":[],"forecast":{"data_status":"inconsistent"},"resolution":{"status":"missing"},"evaluation":{"status":"inconsistent"}})
        self.assertFalse(ans["metadata"]["success"])
        self.assertIn("inconsistent", ans["reply"])
        self.assertEqual(self.calls, [("GET","futuris.invalid","/v1/friday/forecasts/latest")])

    async def test_intelx_unverified_span_not_presented_as_evidence(self):
        ans = await self.invoke("intelx", {"status":"ok","fresh_research":False,"run_id":"r1","objective":"Fixture report","completed_at":"2026-12-20T10:00:00Z","findings":[{"statement":"Unverified","status":"stored_extracted_claim","citation_status":"unverified","citations":[{"title":"Fixture source","url":"https://example.invalid/source","source_id":"src"}]}],"sources":[{"id":"src","title":"Fixture source","url":"https://example.invalid/source"}]})
        self.assertFalse(ans["metadata"]["success"])

    async def test_500_404_and_receipts_are_not_answers(self):
        for peer in QUERIES:
            for status in (404, 500, 200):
                ans = await self.invoke(peer, {"status":"completed","tasks":6}, status)
                self.assertFalse(ans["metadata"]["success"])
                self.assertIn("No new task", ans["reply"])
        self.assertTrue(all(call[0] == "GET" for call in self.calls))

    async def test_conflicting_read_write_is_refused_and_never_dispatched(self):
        route = reads.match_single_read("Show Futuris latest forecast and create another. Read-only.")
        self.assertEqual(route, ("futuris",False))
        ans = await reads.reply_single_read(self.fleet, *route)
        self.assertFalse(ans["metadata"]["success"])
        self.assertEqual(self.calls, [])
        self.assertIsNone(reads.match_single_read("Generate a new Futuris forecast"))
        self.assertIsNone(reads.match_single_read("Ask Inference and VyralX for models and views"))

    async def test_transport_timeout_is_unavailable_without_retry(self):
        real = httpx.AsyncClient
        def fail(request):
            self.calls.append(request.method)
            raise httpx.ReadTimeout("fixture timeout")
        with patch.object(reads.httpx,"AsyncClient",side_effect=lambda **kw:real(transport=httpx.MockTransport(fail), **kw)):
            ans = await reads.reply_single_read(self.fleet,"intelx",True)
        self.assertFalse(ans["metadata"]["success"])
        self.assertIn("ReadTimeout", ans["reply"])
        self.assertEqual(self.calls, ["GET"])

class TestHTTPReadRouting(unittest.TestCase):
    def test_actual_chat_route_selects_typed_read_before_dispatch(self):
        from fastapi.testclient import TestClient
        from friday.api import server
        from unittest.mock import AsyncMock
        read = AsyncMock(side_effect=lambda fleet, peer, allowed: {"reply": f"{peer}: stored data", "metadata":{"success":allowed,"fast_path":True,"agent_id":peer}})
        with patch.object(reads,"reply_single_read",read), patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), patch.object(server,"_finalize_conversation_entry",AsyncMock()):
            for peer, query in QUERIES.items():
                response = TestClient(server.app).post("/api/chat",json={"message":query})
                self.assertEqual(response.status_code,200,response.text[:500])
                self.assertEqual(response.json()["reply"],f"{peer}: stored data")
        self.assertEqual(read.await_count,4)

    def test_http_static_contract_inventory_without_peer_calls(self):
        from fastapi.testclient import TestClient
        from friday.api import server
        from unittest.mock import AsyncMock
        query = "Explain what Forge, Sentinel and Cortex are each responsible for, and identify their existing read-only status and result interfaces, without invoking or changing anything."
        with patch.object(reads,"reply_single_read",AsyncMock(side_effect=AssertionError("No peer call allowed"))), patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), patch.object(server,"_finalize_conversation_entry",AsyncMock()):
            response = TestClient(server.app).post("/api/chat",json={"message":query})
        self.assertEqual(response.status_code,200,response.text[:500])
        self.assertTrue(response.json()["metadata"]["static_contract_inventory"])
        self.assertFalse(response.json()["metadata"]["live_connectivity_verified"])

    def test_http_exact_bilingual_greeting_before_tool_loop(self):
        from fastapi.testclient import TestClient
        from friday.api import server
        from unittest.mock import AsyncMock
        query = "FRIDAY, reply with a brief greeting in English and Telugu. No tools or specialist actions needed."
        with patch.object(reads,"reply_single_read",AsyncMock(side_effect=AssertionError("No peer call allowed"))), patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), patch.object(server,"_finalize_conversation_entry",AsyncMock()):
            response = TestClient(server.app).post("/api/chat",json={"message":query})
        self.assertEqual(response.status_code,200,response.text[:500])
        self.assertIn("నమస్తే",response.json()["reply"])
        self.assertFalse(response.json()["metadata"]["tool_dispatch"])
