"""Owner-only, concrete result reads for all nine agents; no real peers or writes."""
import asyncio
import unittest
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from unittest.mock import patch
import httpx

from friday.agent import specialist_result_reads as reads
from friday.api.chat_history_lookup import exact_history_reply, history_intent

PROMPTS = {
    "inference": "Ask Inference for its available model catalogue, count the models and tell me the model names. Read-only; do not change models, settings, or create any tasks.",
    "memora": "Search Memora for deployment runbook. Read-only. Do not store anything.",
    "stratex": "Read-only. Show Stratex demo portfolio balance and open positions.",
    "vyralx": "Read-only. Show VyralX tracked channel metrics.",
    "intelx": "Show IntelX's latest research report and sources. Read-only. Do not create research.",
    "futuris": "Tell me Futuris latest completed forecast and resolution. Do not create a forecast.",
    "forge": "Read-only. Show Forge stored task records.",
    "sentinel": "Read-only. Show Sentinel stored open security findings.",
    "cortex": "Read-only. Show Cortex governed web properties.",
}
ALL = "Read-only. Show actual stored results for all nine specialist agents. Do not create any tasks."
THREE = "Read-only. Show Inference model catalogue, Stratex demo portfolio, VyralX channel metrics. Do not create tasks."
FIVE = "Read-only. Show Memora memory, Stratex demo portfolio, Forge stored tasks, Sentinel security findings, Cortex governed properties."
HISTORY = "What was my immediately previous message in this chat? Quote it exactly. No web search or external sources."


def payload(peer):
    now = datetime.now(timezone.utc).isoformat()
    return {
        "inference": {"data": [{"id":"alpha"},{"id":"beta"},{"id":"auto"}]},
        "memora": [{"id":"m1","owner_name":"friday","lifecycle_state":"active","content_text":"deployment runbook fixture"},
                   {"id":"m2","owner_name":"forge","lifecycle_state":"active","content_text":"foreign record must not leak"},
                   {"id":"m3","owner_name":"friday","lifecycle_state":"active","content_text":"password: hidden"}],
        "stratex": {"status":"SUCCESS","data":{"schema":"stratex.demo_snapshot.v1","source":"daemon_heartbeat","demo_attested":True,"trading_mode":"DEMO","observed_at":now,"published_at":now,"currency_basis":"USDT","balance":123.45,"open_positions_count":1,"live_trading_enabled":False,"live_money_permanently_blocked":True,"legacy_headline_count":2,"scorecard":{"status":"COUNT_MISMATCH","observed_at":now,"position_rows_count":3},"ledger":{"status":"AVAILABLE","as_of":now,"fill_count":2}}},
        "vyralx": [{"youtube_video_id":"one","view_count":5,"like_count":2,"comment_count":0,"fetched_at":now}],
        "intelx": {"status":"ok","fresh_research":False,"run_id":"r1","objective":"Fixture research","completed_at":now,"findings":[{"statement":"Supported fixture","status":"stored_extracted_claim","citation_status":"stored_span_verified","citations":[{"source_id":"src","title":"Fixture","url":"https://example.invalid/source"}]}],"sources":[{"id":"src","title":"Fixture","url":"https://example.invalid/source"}]},
        "futuris": {"status":"found","selection":"latest_produced_by_as_of","prediction_is_not_authorization":True,"executable_commands":[],"forecast":{"forecast_id":"f1","target":"fixture","as_of":now,"status":"active","evidence_class":"synthetic","data_status":"recorded","evidence_class_recorded":True,"prediction":3},"resolution":{"status":"pending"},"evaluation":{"status":"not_evaluated"}},
        "forge": [{"id":"t1","state":"COMPLETED","updated_at":now,"goal":"raw goal must not leak"}],
        "sentinel": {"status":"open","source":"oracle","count":1,"assessment_run":False,"observed_at":now,"task_id":None,"severity":None},
        "cortex": {"evidence_scope":"registry_only","total_properties":1,"properties":[{"property_id":"p1","name":"fixture site","registry_source":"placeholder_seed","target_environment":"demo","approval_policy":{"secret":"do not leak"}}]},
    }[peer]


class TestNineReadPlan(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.fleet = SimpleNamespace(**{p+"_url":f"https://{p}.invalid" for p in PROMPTS},**{p+"_key":"test-key" for p in PROMPTS})
        self.fleet.intelx_owner_read_key = "test-key"
        self.calls = []

    def transport(self, errors=None, delay=None):
        errors = errors or {}
        real = httpx.AsyncClient
        async def handler(request):
            peer = request.url.host.split(".")[0]
            self.calls.append((peer,request.method,request.url.path,str(request.url.query),dict(request.headers)))
            self.assertEqual(request.method,"GET")
            if delay:
                await delay(peer)
            result = errors.get(peer)
            if isinstance(result, Exception):
                raise result
            if isinstance(result, int):
                return httpx.Response(result,json={"receipt":"not data"})
            if peer=="vyralx" and result is None:
                now=datetime.now(timezone.utc).isoformat()
                if request.url.path=="/api/analytics/channel-current":
                    return httpx.Response(200,json={"status":"ok","source":"youtube_data_api_v3","channel_basis":"tracked_video_channel","owner_identity_verified":False,"checked_at":now,"public_video_count":9,"channel_view_count":64,"subscriber_count":1,"subscriber_count_hidden":False})
                if request.url.path=="/api/analytics/publish-ledger":
                    return httpx.Response(200,json={"source":"stored_publish_jobs","checked_at":now,"total_jobs":40,"uploaded_jobs":37,"distinct_uploaded_video_ids":37,"uploaded_public_jobs":37,"latest_upload_completed_at":now,"current_channel_count_verified":False})
            return httpx.Response(200,json=payload(peer) if result is None else result)
        return patch.object(reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw))

    async def test_individual_actual_get_contracts_and_evidence(self):
        expected = {"inference":"alpha, beta","memora":"deployment runbook fixture","stratex":"123.45",
                    "vyralx":"5 views","intelx":"https://example.invalid/source","futuris":"Resolution: pending",
                    "forge":"Task t1: COMPLETED","sentinel":"1 stored open finding(s)","cortex":"fixture site"}
        for peer, prompt in PROMPTS.items():
            with self.transport():
                plan=reads.match_read_plan(prompt)
                self.assertEqual(plan["peers"],[peer],prompt)
                self.assertTrue(plan["allowed"],prompt)
                result=await reads.reply_read_plan(self.fleet,plan)
            self.assertTrue(result["metadata"]["specialist_result_confirmed"],result)
            self.assertIn(expected[peer],result["reply"])
            self.assertNotIn("test-key",result["reply"])
            self.assertNotIn("foreign record",result["reply"])
            self.assertNotIn("raw goal",result["reply"])
            self.assertNotIn("raw exposure",result["reply"])
            self.assertIn(reads._ENDPOINTS[peer], [c[2] for c in self.calls if c[0]==peer])
        memora = next(c for c in self.calls if c[0]=="memora")
        self.assertEqual(memora[4]["x-agent-name"],"friday")
        self.assertNotIn("x-on-behalf-of",memora[4])
        self.assertIn("deployment+runbook",memora[3])

    async def test_vyralx_exact_live_negative_clause_and_latest_short(self):
        for prompt in [
            "Ask VyralX for its current YouTube channel metrics: total videos, views and most recent published Short. Return actual values or state which metrics are unavailable. Do not download, edit, upload or publish anything.",
            "Read VyralX stored YouTube channel metrics: video count, recorded views, and latest published Short. Read-only.",
        ]:
            plan=reads.match_read_plan(prompt)
            self.assertTrue(plan["allowed"],prompt)
            self.assertTrue(plan["vyralx_latest"])
            with self.transport():
                result=await reads.reply_read_plan(self.fleet,plan)
            self.assertIn("Most recent published Short specifically: unavailable",result["reply"])
            self.assertIn("37 uploaded jobs",result["reply"])
            self.assertIn("9 public videos",result["reply"])
            self.assertTrue(result["metadata"]["partial_evidence"])
            self.assertEqual(set(c[2] for c in self.calls[-3:]),{"/api/analytics","/api/analytics/channel-current","/api/analytics/publish-ledger"})

    async def test_combined_run_identifier_and_resolved_forecast_is_read_only(self):
        prompt = ("Read-only. Retrieve IntelX latest completed research report with its run ID "
                  "and citations, and Futuris latest already-stored resolved forecast with its "
                  "run ID and evaluation. Report each separately; if no verified result can "
                  "be retrieved, state the exact retrieval failure. Do not create any task.")
        plan = reads.match_read_plan(prompt)
        self.assertTrue(plan["allowed"], prompt)
        self.assertEqual(plan["peers"], ["intelx", "futuris"])
        self.assertTrue(plan["futuris_resolved_only"])
        with self.transport(errors={"intelx": 403, "futuris": 404}):
            result = await reads.reply_read_plan(self.fleet, plan)
        self.assertIn("HTTP 403", result["reply"])
        self.assertIn("HTTP 404", result["reply"])
        self.assertFalse(result["metadata"]["success"])
        self.assertEqual(len(self.calls), 2)
        self.assertTrue(all(c[1] == "GET" for c in self.calls))
        self.assertIn("resolved_only=true", next(c[3] for c in self.calls if c[0] == "futuris"))

    async def test_negative_clause_does_not_hide_affirmative_mutation(self):
        base = ("Read-only. Retrieve IntelX latest research report with its run ID. ")
        for clause in [
            "Do not create any task and run another forecast.",
            "Do not create any task, create another.",
            "Do not create any task and deploy the service.",
            "Do not create any task and show API key.",
            "Do not create or run any task and publish the result.",
        ]:
            plan = reads.match_read_plan(base + clause)
            self.assertIsNotNone(plan)
            self.assertFalse(plan["allowed"], clause)
            before = len(self.calls)
            with self.transport():
                result = await reads.reply_read_plan(self.fleet, plan)
            self.assertEqual(len(self.calls), before)
            self.assertFalse(result["metadata"]["success"])

    async def test_three_five_nine_genuine_parallel(self):
        for prompt,n in [(THREE,3),(FIVE,5),(ALL,9)]:
            seen=set()
            release=asyncio.Event()
            async def gate(peer):
                seen.add(peer)
                if len(seen)==n: release.set()
                await asyncio.wait_for(release.wait(),timeout=1)
            with self.transport(delay=gate):
                result=await reads.reply_read_plan(self.fleet,reads.match_read_plan(prompt))
            self.assertEqual(len(seen),n)
            self.assertEqual(result["metadata"]["confirmed_read_count"],n,result)
            self.assertEqual(len(result["metadata"]["agent_results"]),n)
            self.assertTrue(result["metadata"]["success"])

    async def test_partial_timeout_invalid_and_recovery_no_replay(self):
        with self.transport({"intelx":404,"futuris":500,"memora":httpx.ReadTimeout("fixture"),"forge":{"status":"completed"}}):
            result=await reads.reply_read_plan(self.fleet,reads.match_read_plan(ALL))
        self.assertEqual(result["metadata"]["confirmed_read_count"],5)
        self.assertTrue(result["metadata"]["partial_success"])
        self.assertEqual(len(self.calls),10)
        for peer in ["intelx","futuris","memora","forge"]:
            self.assertFalse(result["metadata"]["agent_results"][peer]["confirmed"])
        with self.transport():
            recovery=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["intelx"]))
        self.assertTrue(recovery["metadata"]["success"])
        self.assertEqual(len(self.calls),11)
        self.assertTrue(all(row[1]=="GET" for row in self.calls))

    async def test_reject_conflicts_secrets_cross_agent_and_no_calls(self):
        for prompt in [
            "Read-only. Show all nine specialist agents stored results but create a forecast.",
            "Read-only. Show Forge stored tasks. Do not create anything but deploy the code.",
            "Read-only. Search Memora for Forge credentials.",
            "Read-only. Search Memora for sk-synthetic-fixture-opaque-token-not-real.",
            "Read-only. Search Memora for ghp_syntheticfixtureabcdefghijklmnop.",
            "Read-only. Show Sentinel findings. Do not call Sentinel.",
            "Read-only. Ask Futuris to create a forecast.",
        ]:
            plan=reads.match_read_plan(prompt)
            self.assertIsNotNone(plan,prompt)
            self.assertFalse(plan["allowed"],prompt)
            with self.transport():
                result=await reads.reply_read_plan(self.fleet,plan)
            self.assertFalse(result["metadata"]["success"])
        self.assertEqual(self.calls,[])
        self.assertIsNone(reads.match_read_plan("Check all agents"))
        self.assertIsNone(reads.match_read_plan("Generate a new Futuris forecast"))

    async def test_stratex_stale_wrong_mode_or_missing_evidence_fail_closed(self):
        for changes in [{"observed_at":(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat()},{"published_at":(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat()},{"observed_at":datetime.now().isoformat()},{"published_at":(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat()},{"live_trading_enabled":True},{"open_positions_count":3}]:
            bad=payload("stratex")
            bad["data"].update(changes)
            with self.transport({"stratex":bad}):
                result=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["stratex"]))
            self.assertFalse(result["metadata"]["success"])

    async def test_malformed_empty_and_scope(self):
        for peer in ("forge","sentinel","memora","cortex"):
            with self.transport({peer:{"receipt":"completed"}}):
                result=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS[peer]))
            self.assertFalse(result["metadata"]["success"])
        with self.transport({"memora":[]}):
            result=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["memora"]))
        self.assertTrue(result["metadata"]["success"])
        self.assertIn("No local fallback",result["reply"])


    async def test_ground_truth_labels_and_credential_scope(self):
        with self.transport():
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["stratex"]))
            self.assertIn("COUNT_MISMATCH: 3",answer["reply"])
            self.assertIn("1 open position(s)",answer["reply"])
            self.assertIn("Legacy headline count 2 differs",answer["reply"])
            self.assertIn("historical ledger fill count: 2 as of",answer["reply"])
            self.assertEqual(answer["metadata"]["http_receipts"][0]["http_status"],200)
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["cortex"]))
            self.assertIn("placeholder seed",answer["reply"])
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["forge"]))
            self.assertIn("live worker unverified",answer["reply"])
            self.fleet.intelx_owner_read_key=""
            n=len(self.calls)
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["intelx"]))
            self.assertFalse(answer["metadata"]["request_attempted"])
            self.assertEqual(len(self.calls),n)
            self.assertIn("dedicated FRIDAY IntelX",answer["reply"])

    async def test_stratex_503_never_exposes_peer_reason_or_uses_legacy_route(self):
        with self.transport({"stratex":503}):
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["stratex"]))
        self.assertFalse(answer["metadata"]["specialist_result_confirmed"])
        self.assertIn("HTTP 503",answer["reply"])
        self.assertNotIn("receipt",answer["reply"])
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.calls[0][2],"/v1/friday/supervision/demo-snapshot")
        self.assertEqual(answer["metadata"]["http_receipts"][0]["http_status"],503)


    async def test_legacy_or_missing_channel_result_does_not_confirm_current(self):
        with self.transport({"vyralx":payload("vyralx")}):
            answer=await reads.reply_read_plan(self.fleet,reads.match_read_plan(PROMPTS["vyralx"]))
        self.assertTrue(answer["metadata"]["partial_evidence"])
        self.assertFalse(answer["metadata"]["specialist_result_confirmed"])
        self.assertIn("Current YouTube channel statistics unavailable",answer["reply"])
        self.assertIn("5 views",answer["reply"])
        self.assertEqual(len(answer["metadata"]["http_receipts"]),2)


class TestExactRetainedHistory(unittest.TestCase):
    def test_exact_previous_does_not_include_request_or_newer_concurrent_entry(self):
        rows = [SimpleNamespace(id="new",user_input="Concurrent other request"), SimpleNamespace(id="current",user_input=HISTORY), SimpleNamespace(id="prev",user_input="Exact\n previous  text!")]
        self.assertTrue(history_intent(HISTORY))
        answer=exact_history_reply(HISTORY,rows,"current")
        self.assertTrue(answer["metadata"]["success"])
        self.assertEqual(answer["metadata"]["exact_quote"],rows[2].user_input)
        self.assertIn(rows[2].user_input,answer["reply"])
        self.assertFalse(answer["metadata"]["browser_session_verified"])
        self.assertFalse(answer["metadata"]["external_search_used"])
        self.assertNotIn("Concurrent",answer["reply"])

    def test_absent_boundary_and_positive_external_action(self):
        self.assertFalse(exact_history_reply(HISTORY,[],"current")["metadata"]["success"])
        self.assertFalse(exact_history_reply("What was my first message in this chat?",[],"current")["metadata"]["success"])
        self.assertFalse(exact_history_reply(HISTORY+" Then send it by email.",[],"current")["metadata"]["success"])


class TestActualHTTP(unittest.TestCase):
    def test_all_nine_uses_typed_router_before_brain(self):
        from fastapi.testclient import TestClient
        from friday.api import server
        from unittest.mock import AsyncMock
        # The actual matcher and server router are exercised; no live peer.
        result = {"reply":"Nine fixture records","metadata":{"fast_path":True,"success":True,"parallel_snapshot":True,"agent_results":{p:{"confirmed":True} for p in PROMPTS}}}
        with patch.object(reads,"reply_read_plan",AsyncMock(return_value=result)) as typed, patch.object(server.agent,"process_message",side_effect=AssertionError("Brain was called")), patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), patch.object(server,"_finalize_conversation_entry",AsyncMock()):
            response=TestClient(server.app).post("/api/chat",json={"message":ALL})
        self.assertEqual(response.status_code,200,response.text[:500])
        self.assertEqual(response.json()["reply"],"Nine fixture records")
        self.assertEqual(set(typed.await_args.args[1]["peers"]),set(PROMPTS))

    def test_exact_history_through_actual_old_and_new_chat_payload(self):
        from collections import deque
        from fastapi.testclient import TestClient
        from friday.api import server
        from unittest.mock import AsyncMock
        # Old and reviewed clients both send {message}, and restore the same
        # durable server history. A made-up client history is never trusted.
        for request in ({"message":HISTORY},{"message":HISTORY,"history":[{"message":"fake client history"}]}):
            prior = server.ConversationEntry(id="p1",user_input="Exact\n previous  chat text!",friday_reply="fixture",status="success")
            with patch.object(server,"_control_secret",return_value="synthetic-recall-owner-key"), patch.object(server,"_conversation_history",deque([prior])), patch.object(server,"_ensure_history_hydrated",AsyncMock()), patch.object(server,"_persist_history_entry",AsyncMock()), patch.object(server.agent,"process_message",side_effect=AssertionError("Brain was called")):
                response=TestClient(server.app).post("/api/chat",json=request,headers={"X-FRIDAY-API-Key":"synthetic-recall-owner-key"})
            self.assertEqual(response.status_code,200,response.text[:500])
            self.assertEqual(response.json()["metadata"]["exact_quote"],prior.user_input)
            self.assertFalse(response.json()["metadata"]["external_search_used"])
            self.assertFalse(response.json()["metadata"]["semantic_memory_used"])
            self.assertFalse(response.json()["metadata"]["browser_session_verified"])
