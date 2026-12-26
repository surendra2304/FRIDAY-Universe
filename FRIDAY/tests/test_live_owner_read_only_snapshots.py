"""Regress owner-facing compound reads and local-history citations."""
from types import SimpleNamespace
from unittest import TestCase, mock
import threading
import time
import httpx

from friday.agent.mixins.cognitive import CognitiveMixin
from friday.agent import read_only_snapshots as snaps
from friday.cognition.source_cards import attach_source_cards
from friday.core.types import AgentResponse, Message, Role, ToolResult

OWNER_QUERY = (
    "If I told you to like if I told you to see how many models in Inference "
    "and also see the current portfolio in Stratex and also the views in VyralX, "
    "can you handle all three simultaneously?"
)
LIVE_QUERY = ("Hello FRIDAY. Please give me a short, read-only status report: Inference model availability, "
              "Stratex demo portfolio balance and open positions, and VyralX channel views. "
              "Check the three independently in parallel, distinguish confirmed results from unavailable data, and do not change anything.")

class Memory:
    def __init__(self, messages=()):
        self.messages = list(messages)
    def get_messages(self):
        return list(self.messages)
    def add_message(self, message):
        self.messages.append(message)

class Entry(CognitiveMixin):
    def __init__(self, messages=()):
        self.memory = Memory(messages)
        self.later_calls = 0
    def normalize_wake_phrase(self, user_input):
        return user_input.strip()
    def _greeting_fast_path(self, _):
        return None
    def _conversational_fast_path(self, _):
        return None
    def __getattr__(self, name):
        if name.endswith("_fast_path"):
            def later(*args, **kwargs):
                self.later_calls += 1
                return AgentResponse(content="legacy single-agent path")
            return later
        raise AttributeError(name)

class SnapshotTests(TestCase):
    def test_both_owner_phrasings(self):
        for q in (OWNER_QUERY, LIVE_QUERY):
            self.assertEqual(snaps.match_parallel_snapshot(q), ["inference", "stratex", "vyralx"])
    def test_mutating_request_not_intercepted(self):
        for text in ("Check Inference models, Stratex balance and upload VyralX videos",
                     "Check Inference models, then buy on Stratex and show balance",
                     "Check models in Inference and Stratex balance; delete files"):
            self.assertEqual(snaps.match_parallel_snapshot(text), [])
    def test_no_metric_no_intercept_and_single_peer_unchanged(self):
        self.assertEqual(snaps.match_parallel_snapshot("Check Inference models and VyralX"), [])
        self.assertEqual(snaps.match_parallel_snapshot("Check my Stratex balance"), [])
    def test_real_entrypoint_parallel_success(self):
        barrier = threading.Barrier(3, timeout=3)
        def read(peer, path):
            barrier.wait()
            if peer == "inference":
                self.assertEqual(path, "/v1/models")
                return {"data": [{"id": "a"}, {"id": "b"}, {"id": "a"}, {"id": "auto"}]}
            self.assertEqual(path, "/api/analytics")
            return [{"youtube_video_id": "a", "view_count": 100, "fetched_at": "2026-01-01T00:00:00Z"},
                    {"youtube_video_id": "a", "view_count": 150, "fetched_at": "2026-01-02T00:00:00Z"},
                    {"youtube_video_id": "b", "view_count": 50, "fetched_at": "2026-01-01T00:00:00Z"}]
        def portfolio():
            barrier.wait()
            return ("Confirmed balance 42, 3 open positions; demo only.", True)
        agent = Entry()
        with mock.patch.object(snaps, "_get_peer_json", side_effect=read), mock.patch.object(snaps, "_stratex_snapshot", side_effect=portfolio):
            result = agent.process_message(OWNER_QUERY)
        self.assertTrue(result.metadata["success"], result.content)
        self.assertEqual(agent.later_calls, 0)
        self.assertIn("2 distinct", result.content)
        self.assertIn("42", result.content)
        self.assertIn("200 recorded views", result.content)
        self.assertIn("not a verified live channel-wide total", result.content)
        self.assertEqual(len(agent.memory.messages), 2)
    def test_entrypoint_partial_and_recovery(self):
        agent = Entry()
        with mock.patch.object(snaps, "_inference_snapshot", return_value=("2 models", True)), mock.patch.object(snaps, "_stratex_snapshot", return_value=("demo 42", True)), mock.patch.object(snaps, "_vyralx_snapshot", side_effect=[TimeoutError("fake"), ("100 views", True)]):
            failed = agent.process_message(LIVE_QUERY)
            recovered = agent.process_message(LIVE_QUERY)
        self.assertTrue(failed.metadata["partial_success"])
        self.assertFalse(failed.metadata["agent_results"]["vyralx"]["confirmed"])
        self.assertIn("Unavailable", failed.content)
        self.assertTrue(recovered.metadata["success"])
        self.assertEqual(agent.later_calls, 0)
    def test_empty_metrics_is_not_zero_channel_views(self):
        with mock.patch.object(snaps, "_get_peer_json", return_value=[]):
            text, ok = snaps._vyralx_snapshot()
        self.assertFalse(ok)
        self.assertIn("not zero", text)
    def test_invalid_metrics_and_duplicate_conflict(self):
        for rows in ([{"youtube_video_id": "a", "view_count": True, "fetched_at": "2026-01-01T00:00:00Z"}],
                     [{"youtube_video_id": "a", "view_count": 10, "fetched_at": "bad"}],
                     [{"youtube_video_id": "a", "view_count": 10, "fetched_at": "2026-01-01T00:00:00Z"}, {"youtube_video_id": "a", "view_count": 20, "fetched_at": "2026-01-01T00:00:00Z"}]):
            with mock.patch.object(snaps, "_get_peer_json", return_value=rows):
                self.assertFalse(snaps._vyralx_snapshot()[1])
    def test_invalid_catalogue(self):
        with mock.patch.object(snaps, "_get_peer_json", return_value={"data": [{"id": None}]}):
            self.assertFalse(snaps._inference_snapshot()[1])
    def test_timed_out_branch_retains_other_results(self):
        release = threading.Event()
        try:
            with mock.patch.object(snaps, "_inference_snapshot", return_value=("model", True)), mock.patch.object(snaps, "_vyralx_snapshot", side_effect=lambda: (release.wait(1), True)):
                result = snaps.run_parallel_snapshot(["inference","vyralx"], timeout=.05)
            self.assertTrue(result["inference"][1])
            self.assertFalse(result["vyralx"][1])
        finally:
            release.set()
    def test_history_without_reliable_session_boundary(self):
        agent = Entry([Message(role=Role.USER, content="Older unrelated conversation")])
        result = attach_source_cards(agent.process_message("Forward the first message. What's the first word I talked after enabling this live chat?"))
        self.assertFalse(result.metadata["success"])
        self.assertIn("start boundary", result.content)
        self.assertNotIn("Older unrelated", result.content)
        self.assertNotIn("Sources:", result.content)
        self.assertEqual(agent.later_calls, 0)
    def test_history_previous_message_not_tool_or_assistant(self):
        agent = Entry([Message(role=Role.USER, content="My genuine question"), Message(role=Role.ASSISTANT, content="answer"), Message(role=Role.TOOL, content="https://news.example/old")])
        result = attach_source_cards(agent.process_message("What was my previous message?"))
        self.assertIn("My genuine question", result.content)
        self.assertNotIn("https://", result.content)
        self.assertEqual(agent.later_calls, 0)
    def test_source_cards_ignore_memory_and_failure_links(self):
        response = AgentResponse(content="History answer.", tool_results=[ToolResult(name="memory_search", content="https://old.example/space"), ToolResult(name="web_search", content="https://failed.example/x", is_error=True)])
        out = attach_source_cards(response)
        self.assertEqual(out.content, "History answer.")
    def test_source_cards_keep_actual_successful_research(self):
        response = AgentResponse(content="Research answer.", tool_results=[ToolResult(name="web_search", content="https://document.example/research"), ToolResult(name="memory_search", content="https://unrelated.example/old")])
        out = attach_source_cards(response)
        self.assertIn("https://document.example/research", out.content)
        self.assertNotIn("https://unrelated.example/old", out.content)

    def test_read_transport_gets_fixed_routes_without_refresh(self):
        calls = []
        def handler(req):
            calls.append((req.method, req.url.path, req.headers.get("X-INFERENCE-API-KEY"), req.headers.get("X-API-Key")))
            return httpx.Response(200, json={"data": [{"id": "fixture"}]}) if req.url.path == "/v1/models" else httpx.Response(200, json=[{"youtube_video_id": "vid", "view_count": 5, "fetched_at": "2026-01-01T00:00:00Z"}])
        from friday.ecosystem import fleet_client
        real_client = httpx.Client
        fixture_fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="synthetic-a", vyralx_url="https://vyralx.invalid", vyralx_key="synthetic-b")
        with mock.patch.object(fleet_client, "FleetClient", return_value=fixture_fleet), mock.patch.object(snaps.httpx, "Client", side_effect=lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw)):
            self.assertTrue(snaps._inference_snapshot()[1])
            self.assertTrue(snaps._vyralx_snapshot()[1])
        self.assertEqual(calls, [("GET", "/v1/models", "synthetic-a", None), ("GET", "/api/analytics", None, "synthetic-b")])
    def test_stratex_fixed_read_and_unconfirmed_data(self):
        from friday.tools.builtin import stratex_portfolio
        good=ToolResult(name="stratex_portfolio", content="Ledger P&L: 5 closed trades", metadata={"stratex":{"balance":"100.25","position_count":4}})
        bad=ToolResult(name="stratex_portfolio", content="not confirmed", metadata={"stratex":{"balance":None,"position_count":0}})
        with mock.patch.object(stratex_portfolio, "StratexPortfolioTool") as tool:
            tool.return_value.execute.side_effect=[good,bad]
            text,ok=snaps._stratex_snapshot()
            self.assertTrue(ok)
            self.assertIn("100.25",text)
            self.assertIn("5 closed trades",text)
            self.assertFalse(snaps._stratex_snapshot()[1])
            self.assertEqual(tool.return_value.execute.call_args.kwargs["kind"],"portfolio")
    def test_history_unavailable_not_routed_to_web(self):
        agent=Entry()
        with mock.patch.object(agent.memory, "get_messages", side_effect=RuntimeError("unavailable")):
            result=agent.process_message("What was my previous message?")
        self.assertFalse(result.metadata["success"])
        self.assertIn("cannot read", result.content)
        self.assertEqual(agent.later_calls,0)
