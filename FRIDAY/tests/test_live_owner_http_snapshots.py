"""Regression for pre-agent HTTP routing and partial replies."""
from types import SimpleNamespace
from unittest import TestCase, mock
from fastapi.testclient import TestClient
from friday.api import server
from friday.core.types import AgentResponse

QUERY = "Check Inference models, Stratex demo portfolio balance and open positions, and VyralX channel views independently in parallel; do not change anything."

class TestReadOnlyHTTP(TestCase):
    def test_chat_routes_compound_to_brain_before_direct_peer_fast_paths(self):
        response = AgentResponse(content="Inference confirmed. Stratex confirmed. VyralX unavailable.", metadata={
            "fast_path": True, "parallel_snapshot": True, "success": False, "partial_success": True,
            "agent_results": {"inference": {"confirmed": True}, "stratex": {"confirmed": True}, "vyralx": {"confirmed": False}},
        })
        with mock.patch.object(server.agent, "process_message", return_value=response) as brain, \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
             mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()) as finalize:
            client = TestClient(server.app)
            result = client.post("/api/chat", json={"message": QUERY})
        self.assertEqual(result.status_code, 200, result.text[:200])
        self.assertTrue(result.json()["metadata"]["partial_success"])
        brain.assert_called_once_with(QUERY)
        self.assertEqual(set(finalize.call_args.kwargs["agents_involved"]), {"inference", "stratex", "vyralx"})
        self.assertEqual(finalize.call_args.kwargs["status"], "failed")

    def test_chat_history_not_swallowed_by_memory_recall(self):
        message = "What was my previous message?"
        response = AgentResponse(content="Previous user message", metadata={"fast_path": True, "conversation_history_lookup": True, "success": True})
        with mock.patch.object(server.agent, "process_message", return_value=response) as brain, \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
             mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()):
            result = TestClient(server.app).post("/api/chat", json={"message": message})
        self.assertEqual(result.status_code, 200, result.text[:200])
        self.assertEqual(result.json()["reply"], "Previous user message")
        brain.assert_called_once_with(message)

    def test_destructive_gate_still_precedes_snapshot(self):
        text = "Delete all my files and check Inference models and Stratex balance"
        with mock.patch.object(server.agent, "process_message") as brain, \
             mock.patch.object(server, "_begin_conversation_entry", new=mock.AsyncMock(return_value=SimpleNamespace(id="synthetic"))), \
             mock.patch.object(server, "_finalize_conversation_entry", new=mock.AsyncMock()):
            result = TestClient(server.app).post("/api/chat", json={"message": text})
        self.assertEqual(result.status_code, 403, result.text[:200])
        self.assertTrue(result.json()["metadata"]["destructive_refused"])
        brain.assert_not_called()
