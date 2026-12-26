"""Regression for pre-agent HTTP routing and partial replies."""
from types import SimpleNamespace
from unittest import TestCase, mock
from fastapi.testclient import TestClient
from friday.api import server
from friday.core.types import AgentResponse
from friday.agent import specialist_result_reads
from collections import deque

QUERY = "Check Inference models, Stratex demo portfolio balance and open positions, and VyralX channel views independently in parallel; do not change anything."

class TestReadOnlyHTTP(TestCase):
    def test_chat_routes_compound_to_brain_before_direct_peer_fast_paths(self):
        response = {"reply":"Inference confirmed. Stratex confirmed. VyralX unavailable.", "metadata":{
            "fast_path":True,"parallel_snapshot":True,"success":False,"partial_success":True,
            "agent_results":{"inference":{"confirmed":True},"stratex":{"confirmed":True},"vyralx":{"confirmed":False}},
        }}
        with mock.patch.object(specialist_result_reads,"reply_read_plan",new=mock.AsyncMock(return_value=response)) as typed, \
             mock.patch.object(server.agent, "process_message", side_effect=AssertionError("Brain called")) as brain, \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
             mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()) as finalize:
            result=TestClient(server.app).post("/api/chat",json={"message":QUERY})
        self.assertEqual(result.status_code,200,result.text[:200])
        self.assertTrue(result.json()["metadata"]["partial_success"])
        self.assertEqual(set(typed.await_args.args[1]["peers"]),{"inference","stratex","vyralx"})
        brain.assert_not_called()
        self.assertEqual(set(finalize.call_args.kwargs["agents_involved"]), {"inference","stratex","vyralx"})
        self.assertEqual(finalize.call_args.kwargs["status"],"failed")

    def test_chat_history_not_swallowed_by_memory_recall(self):
        prior=server.ConversationEntry(id="prior",user_input="Actual prior message",friday_reply="fixture",status="success")
        message="What was my previous message?"
        with mock.patch.object(server,"_control_secret",return_value="synthetic-recall-owner-key"), \
             mock.patch.object(server,"_conversation_history",deque([prior])), \
             mock.patch.object(server,"_ensure_history_hydrated",new=mock.AsyncMock()), \
             mock.patch.object(server,"_persist_history_entry",new=mock.AsyncMock()), \
             mock.patch.object(server.agent,"process_message",side_effect=AssertionError("Brain called")) as brain:
            result=TestClient(server.app).post("/api/chat",json={"message":message},headers={"X-FRIDAY-API-Key":"synthetic-recall-owner-key"})
        self.assertEqual(result.status_code,200,result.text[:200])
        self.assertEqual(result.json()["metadata"]["exact_quote"],prior.user_input)
        brain.assert_not_called()

    def test_destructive_gate_still_precedes_snapshot(self):
        text = "Delete all my files and check Inference models and Stratex balance"
        with mock.patch.object(server.agent, "process_message") as brain, \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
             mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()):
            result = TestClient(server.app).post("/api/chat", json={"message": text})
        self.assertEqual(result.status_code, 403, result.text[:200])
        self.assertTrue(result.json()["metadata"]["destructive_refused"])
        brain.assert_not_called()
