"""Live owner capability/repair intent routing; no real cloud calls."""
import asyncio
import os
import unittest
from types import SimpleNamespace
from unittest import mock
import httpx
from fastapi.testclient import TestClient
from friday.autonomous import owner_capabilities as caps
from friday.autonomous.repair_loop import AutonomousRepairLoop, LoopConfig
from friday.api import server

QUERY = "FRIDAY, describe your actual capabilities to inspect your own repository, OCI, AWS, DuckDNS, LiveKit, GitHub and agent services. Which are connected, and which are not? Perform only read-only checks; do not change anything."

class TestCapabilityInventory(unittest.TestCase):
    def test_exact_owner_phrase_and_ordinary_commands(self):
        self.assertEqual(caps.match_inventory(QUERY), ["repository","oci","aws","duckdns","livekit","github","fleet"])
        self.assertEqual(caps.match_inventory("Can you access my Oracle Cloud?"), ["oci"])
        for text in ("check GitHub issue 12", "check all agents", "create GitHub repo", "deploy AWS agent", "list GitHub issues"):
            self.assertEqual(caps.match_inventory(text), [])
        self.assertTrue(caps.match_repair_request("FRIDAY, fix yourself now."))
        self.assertTrue(caps.match_repair_request("You fix yourself."))
        self.assertFalse(caps.match_repair_request("Fix it and send an email"))

    def test_http_capability_report_precedes_generic_success(self):
        agent = SimpleNamespace(tools=SimpleNamespace(list_tools=lambda: [SimpleNamespace(name="read_own_codebase"), SimpleNamespace(name="self_repair")]))
        fleet = SimpleNamespace(get_all_statuses=mock.AsyncMock(return_value=[SimpleNamespace(id="stratex", status="DEGRADED"), SimpleNamespace(id="inference", status="REACHABLE")]))
        repair = SimpleNamespace(status=lambda: {"status": "NOT_CONFIGURED"})
        with mock.patch.object(server, "agent", agent), mock.patch.object(server, "fleet_client", fleet), mock.patch.object(server, "repair_loop", repair), \
             mock.patch.object(caps, "_repo_status", return_value="Local Git revision fixture read"), mock.patch.object(caps, "_github_status", return_value="Authenticated GET fixture succeeded"), \
             mock.patch.object(caps, "_dns_status", return_value="HTTPS route fixture"), mock.patch.object(caps, "_livekit_status", return_value="Voice worker HTTP 503"), \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()):
            result = TestClient(server.app).post("/api/chat", json={"message": QUERY})
        self.assertEqual(result.status_code, 200, result.text[:500])
        data=result.json()
        self.assertTrue(data["metadata"]["runtime_capability_inventory"])
        self.assertIn("**OCI:** No verified tenancy",data["reply"])
        self.assertIn("**AWS:** No verified AWS",data["reply"])
        self.assertIn("stratex: DEGRADED",data["reply"])
        self.assertIn("forge: NOT_REPORTED",data["reply"])
        self.assertIn("read_own_codebase",data["reply"])
        self.assertNotIn("launch Windows applications",data["reply"])
        fleet.get_all_statuses.assert_awaited_once_with(force_refresh=True)

    def test_http_explicit_repair_returns_pending_review_receipt(self):
        repair = SimpleNamespace(request_review_pass=mock.Mock(return_value={"status":"QUEUED","request_id":"repair_review_fixture"}))
        with mock.patch.object(server,"repair_loop",repair), mock.patch.object(server,"_begin_conversation_entry",new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), mock.patch.object(server,"_finalize_conversation_entry",new=mock.AsyncMock()):
            result=TestClient(server.app).post("/api/chat",json={"message":"Fix yourself"})
        self.assertEqual(result.status_code,202,result.text[:500])
        self.assertFalse(result.json()["metadata"]["approved_or_applied"])
        self.assertIn("repair_review_fixture",result.json()["reply"])
        repair.request_review_pass.assert_called_once_with()

    def test_http_missing_loop_configuration_truthful(self):
        repair = SimpleNamespace(request_review_pass=mock.Mock(return_value={"status":"NOT_CONFIGURED","missing":["fixture"]}))
        with mock.patch.object(server,"repair_loop",repair), mock.patch.object(server,"_begin_conversation_entry",new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), mock.patch.object(server,"_finalize_conversation_entry",new=mock.AsyncMock()):
            result=TestClient(server.app).post("/api/chat",json={"message":"Fix yourself"})
        self.assertEqual(result.status_code,200,result.text[:500])
        self.assertFalse(result.json()["metadata"]["success"])
        self.assertIn("No repair was attempted",result.json()["reply"])

    def test_actual_fixed_get_routes_and_no_token_echo(self):
        from friday.core import config
        calls=[]
        def handler(request):
            calls.append((request.method,request.url.host,request.url.path,request.headers.get("Authorization")))
            if request.url.host=="api.github.com":
                return httpx.Response(200,json={"full_name":"surendra2304/FRIDAY-Universe"})
            if request.url.host=="127.0.0.1":
                return httpx.Response(503,text="Unavailable")
            return httpx.Response(200,text="ok")
        real_client=httpx.Client
        with mock.patch.object(config,"get_settings",return_value=SimpleNamespace(github_token="synthetic-token")), mock.patch.object(caps.httpx,"Client",side_effect=lambda **kw:real_client(transport=httpx.MockTransport(handler),**kw)), mock.patch.dict(os.environ,{"LIVEKIT_URL":"wss://fixture.invalid"}):
            github=caps._github_status()
            dns=caps._dns_status()
            livekit=caps._livekit_status()
        self.assertEqual(calls,[("GET","api.github.com","/repos/surendra2304/FRIDAY-Universe","Bearer synthetic-token"),("GET","friday-universe.duckdns.org","/",None),("GET","127.0.0.1","/health",None)])
        self.assertIn("Authenticated",github)
        self.assertNotIn("synthetic-token",github)
        self.assertIn("route response only",dns)
        self.assertIn("503",livekit)

    def test_repo_actual_git_probe_reports_scope_not_remote_access(self):
        with mock.patch.object(caps.subprocess,"run",side_effect=[SimpleNamespace(stdout="a"*40+"\n"),SimpleNamespace(stdout="FRIDAY\nInference\n")]) as run:
            result=caps._repo_status()
        self.assertIn("2/10",result)
        self.assertIn("not verified",result)
        self.assertTrue(all(c.kwargs["timeout"]==4 for c in run.call_args_list))
        self.assertTrue(all("remote" not in c.args[0] for c in run.call_args_list))

class TestRepairCoalescing(unittest.IsolatedAsyncioTestCase):
    async def test_disabled_config_does_not_queue(self):
        loop=AutonomousRepairLoop(LoopConfig())
        self.assertEqual(loop.request_review_pass()["status"],"NOT_CONFIGURED")
        self.assertIsNone(loop._pass_task)

    async def test_manual_and_scheduled_pass_coalesce(self):
        cfg=LoopConfig(enabled=True,watchlist_path="fixture",gate_url="https://fixture.invalid",gate_key="fixture",review_key="fixture")
        loop=AutonomousRepairLoop(cfg)
        entered=asyncio.Event()
        release=asyncio.Event()
        async def body():
            entered.set()
            await release.wait()
            return {"status":"COMPLETED","specs":1,"unfinished":0,"waiting_on_owner":1}
        with mock.patch.object(loop,"_run_pass",new=mock.AsyncMock(side_effect=body)) as actual:
            queued=loop.request_review_pass()
            self.assertEqual(queued["status"],"QUEUED")
            await entered.wait()
            repeated=loop.request_review_pass()
            scheduled=asyncio.create_task(loop.run_once())
            await asyncio.sleep(0)
            release.set()
            result=await scheduled
            await asyncio.sleep(0)
            actual.assert_awaited_once()
        self.assertEqual(repeated["request_id"],queued["request_id"])
        self.assertEqual(repeated["status"],"ALREADY_RUNNING")
        self.assertEqual(result["waiting_on_owner"],1)
        status=loop.status()["manual_request"]
        self.assertEqual(status["status"],"REVIEW_PASS_FINISHED")
        self.assertEqual(status["waiting_on_owner"],1)

    async def test_shutdown_cancels_active_manual_pass(self):
        cfg=LoopConfig(enabled=True,watchlist_path="fixture",gate_url="https://fixture.invalid",gate_key="fixture",review_key="fixture")
        loop=AutonomousRepairLoop(cfg)
        started=asyncio.Event()
        never=asyncio.Event()
        async def body():
            started.set()
            await never.wait()
            raise AssertionError("should be cancelled")
        with mock.patch.object(loop,"_run_pass",new=mock.AsyncMock(side_effect=body)):
            receipt=loop.request_review_pass()
            await started.wait()
            await loop.cancel_active_pass()
            await asyncio.sleep(0)
        self.assertTrue(loop._pass_task.cancelled())
        self.assertEqual(loop.status()["manual_request"]["request_id"],receipt["request_id"])
        self.assertEqual(loop.status()["manual_request"]["outcome"],"CANCELLED")

    async def test_empty_watchlist_does_not_invoke_gate(self):
        cfg=LoopConfig(enabled=True,watchlist_path="fixture",gate_url="https://fixture.invalid",gate_key="fixture",review_key="fixture")
        loop=AutonomousRepairLoop(cfg)
        with mock.patch.object(loop,"_load_specs",return_value=[]), mock.patch.object(loop,"_drive",new=mock.AsyncMock()) as drive:
            result=await loop.run_once()
        self.assertEqual(result["status"],"NOT_CONFIGURED")
        drive.assert_not_awaited()
