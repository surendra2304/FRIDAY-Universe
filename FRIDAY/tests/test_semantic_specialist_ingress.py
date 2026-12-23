"""Shared ingress and voice evidence regressions; no real peer, provider or hardware."""
import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from friday.agent import specialist_result_reads
from friday.routing.specialist_semantic_planner import owner_specialist_read_authorized
from friday.voice.brain_bridge import VoiceBrainBridge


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
             patch.object(server, "execute_command", side_effect=inspect_scope):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-control-token":"legacy-fixture"},
                                                   json={"message": "what is the current stratex balance"})
        assert response.status_code == 200
        assert response.json()["metadata"]["owner"] is False
    finally:
        server.app.dependency_overrides.pop(control, None)


def test_voice_bridge_keeps_configured_model_scope_in_spoken_evidence():
    actual = "Configured model catalogue: 7 distinct model(s). Catalogue membership is not live provider serving proof."
    async def go(evidence):
        meta = {"success": True, "spoken_summary": "We are currently using seven models."}
        if evidence:
            meta.update(read_only=True, read_endpoint="/v1/models")
        def handle(req):
            return httpx.Response(200, json={"reply": actual, "metadata": meta})
        async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
            return await VoiceBrainBridge(client=client)._send(client, "What models are being used in Inference?")
    result = asyncio.run(go(True))
    assert result["spoken_reply"] == actual
    assert result["specialist_evidence"] is True
    assert "currently using" not in result["spoken_reply"]
    normal = asyncio.run(go(False))
    assert normal["spoken_reply"] == "We are currently using seven models."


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
