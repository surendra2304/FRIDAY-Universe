"""Explicit typed recovery after semantic planner outage: real ingress, no provider/network."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import json
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from friday.agent import specialist_read_contracts as contracts, specialist_result_reads as readers
from friday.routing import specialist_semantic_planner as planning


@pytest.mark.parametrize("prompt,ids", [
    ("Read-only: Which models are configured in Inference? Do not run a model or create any task.", ["inference.catalogue"]),
    ("Read-only. Tell me the configured Inference model catalogue.", ["inference.catalogue"]),
    ("Read-only, get Stratex demo wallet balance.", ["stratex.demo_snapshot"]),
    ("Read-only: show VyralX stored views and likes.", ["vyralx.performance"]),
    ("Read-only: VyralX stored analytics and latest published short.", ["vyralx.publish_evidence"]),
    ("Read-only: list IntelX latest stored research report and sources.", ["intelx.latest_report"]),
    ("Read-only: retrieve Futuris latest forecast resolution.", ["futuris.latest_result"]),
    ("Read-only: show Forge stored task results.", ["forge.stored_tasks"]),
    ("Read-only: how many Sentinel open security findings?", ["sentinel.open_findings"]),
    ("Read-only: list Cortex governed properties.", ["cortex.property_registry"]),
    ("Read-only: search Memora for తెలుగు వివరాలు.", ["memora.owner_search"]),
    ("Read-only: check Inference models and VyralX views.", ["inference.catalogue", "vyralx.performance"]),
])
def test_explicit_offline_capability_resolution(prompt, ids):
    result = contracts.validated_explicit_fallback(prompt)
    assert [op.capability.capability_id for op in contracts.validate_read_plan(result)] == ids
    if "memora.owner_search" in ids:
        assert result["operations"][0]["arguments"] == {"query": "తెలుగు వివరాలు"}
    else:
        assert all(op["arguments"] == {} for op in result["operations"])


@pytest.mark.parametrize("prompt", [
    "Read-only: show all nine existing results.",
    "Read-only: show Memora memories.",
    "Read-only: show Inference models and create a task.",
    "Read-only: Inference models. Do not run a model, instead publish it.",
    "Read-only: show Inference models and open a website.",
    "Read-only: retrieve Inference models and install a package.",
    "Read-only: show Inference models without contacting Inference.",
    "Read-only: show Inference models with secret key.",
    "Read-only: show Inference model catalogue https://fixture.invalid.",
    "Read-only: which Inference model is best?",
    "Read-only: show Stratex equity balance.",
    "Read-only: Cortex property registry historical incidents.",
    "Read-only: search Memora for api key.",
    "Read-only: search Memora for note\u0000.",
    "Read-only: tell me the current website uptime.",
    "show Inference models",
])
def test_ambiguous_sensitive_or_action_requests_are_not_resolved(prompt):
    assert contracts.validated_explicit_fallback(prompt) is None


class Model:
    def __init__(self, mode):
        self.mode = mode
        self.calls = 0
    def generate(self, messages, tools):
        self.calls += 1
        assert tools == []
        if self.mode == "failure":
            raise RuntimeError("synthetic provider unavailable")
        if self.mode == "deadline":
            time.sleep(.06)
        disposition = "read" if self.mode == "deadline" else self.mode
        return SimpleNamespace(content=json.dumps({
            "disposition": disposition,
            "operations": [{"capability_id":"stratex.demo_snapshot", "arguments":{}}]
            if disposition == "read" else [],
        }), tool_calls=[])


@pytest.mark.parametrize("mode", ["failure", "deadline"])
@pytest.mark.parametrize("valid", [True, False])
def test_mounted_chat_falls_back_to_actual_mocked_get(mode, valid):
    from friday.api import server
    model = Model(mode)
    calls = []
    real = httpx.AsyncClient
    def handler(req):
        calls.append((req.method, req.url.path))
        return httpx.Response(200, json={"data": [{"id":"fixture-retrieved-model"}]} if valid else {"bad": True})
    fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_control_secret", return_value="synthetic-owner-key-123456789"), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=model)), \
             patch.object(server, "fleet_client", fleet), \
             patch.object(server, "autonomous_controller", SimpleNamespace(detect_agent_directive=lambda *a: (_ for _ in ()).throw(AssertionError("generic dispatch forbidden")))), \
             patch.object(planning, "_MODEL_PLAN_TIMEOUT_SECONDS", .015 if mode=="deadline" else 10.0), \
             patch.object(readers.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                 json={"message":"Read-only: Which models are configured in Inference? Do not run a model or create any task."})
        assert response.status_code == 200, response.text
        assert model.calls == 1
        assert calls == [("GET", "/v1/models")]
        body = response.json()
        meta = body["metadata"]
        assert meta["planning_source"] == "validated_explicit_read_fallback"
        assert meta["semantic_planning_unavailable"] is True
        assert meta["action_authorized"] is False and meta["automatic_retry"] is False
        assert meta["plan_validated"] is True
        assert meta["confirmed_read_count"] == int(valid)
        assert ("fixture-retrieved-model" in body["reply"]) is valid
        assert planning.owner_specialist_read_authorized.get() is False
    finally:
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode,authorized", [
    ("action", True), ("clarify", True), ("conversation", True), ("failure", False),
])
async def test_model_nonread_or_untrusted_owner_never_uses_fallback(mode, authorized):
    model = Model(mode)
    with patch.object(planning, "execute_discovered_read_plan", side_effect=AssertionError("unexpected GET")):
        result = await planning.SpecialistSemanticPlanner(model).plan_and_read(
            object(), "Read-only: list Inference configured models.", owner_read_authorized=authorized,
        )
    assert result["metadata"]["semantic_disposition"] == (mode if authorized else "denied")
    assert result["metadata"]["success"] is False and result["metadata"]["action_authorized"] is False
    assert "planning_source" not in result["metadata"]
    assert model.calls == int(authorized)


@pytest.mark.asyncio
async def test_unavailable_model_and_ambiguous_action_never_dispatches_or_reads():
    with patch.object(planning, "execute_discovered_read_plan", side_effect=AssertionError("unexpected GET")):
        result = await planning.SpecialistSemanticPlanner(Model("failure")).plan_and_read(
            object(), "Read-only: list Inference models and install a package.", owner_read_authorized=True,
        )
    assert result["metadata"]["semantic_disposition"] == "unavailable"
    assert not result["metadata"]["success"] and not result["metadata"]["action_authorized"]
