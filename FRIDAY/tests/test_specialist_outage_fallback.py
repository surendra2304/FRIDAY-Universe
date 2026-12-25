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
                 json={"message":"Please give me a read-only view of the configured Inference model catalogue. Do not run a model or create any task."})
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
            object(), "Please give me a read-only view of Inference configured models.", owner_read_authorized=authorized,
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


# The outage fallback still has its original exception/deadline controls above.
# Only the narrower leading explicit evidence contract is allowed to skip
# semantic intent inference, and its result still comes from the typed GET.
@pytest.mark.parametrize("prompt,ident", [
    ("Read-only: Which models are configured in Inference? Do not run a model or create any task.", "inference.catalogue"),
    ("Read-only. Tell me the configured Inference model catalogue.", "inference.catalogue"),
    ("Read-only, get Stratex demo wallet balance.", "stratex.demo_snapshot"),
    ("Read-only: show VyralX stored views and likes.", "vyralx.performance"),
    ("Read-only: VyralX stored analytics and latest published short.", "vyralx.publish_evidence"),
    ("Read-only: list IntelX latest stored research report and sources.", "intelx.latest_report"),
    ("Read-only: retrieve Futuris latest stored forecast resolution.", "futuris.latest_result"),
    ("Read-only: show Forge stored task results.", "forge.stored_tasks"),
    ("Read-only: how many Sentinel stored open security findings?", "sentinel.open_findings"),
    ("Read-only: How many stored open Sentinel security findings?", "sentinel.open_findings"),
    ("Read-only: count stored Stratex demo open positions.", "stratex.demo_snapshot"),
    ("Read-only: How many stored Sentinel security findings are open?", "sentinel.open_findings"),
    ("Read-only: list Cortex governed properties.", "cortex.property_registry"),
    ("Read-only: search Memora for తెలుగు వివరాలు.", "memora.owner_search"),
])
def test_direct_requires_exact_registered_evidence_scope(prompt, ident):
    plan = contracts.validated_explicit_direct_plan(prompt)
    assert len(plan["operations"]) == 1
    assert contracts.validate_read_plan(plan)[0].capability.capability_id == ident


@pytest.mark.parametrize("prompt", [
    "List Inference configured models.",
    "Please give me a read-only view of Inference configured models.",
    "Read-only: list Inference models.",
    "Read-only: list Inference configured models and VyralX stored views.",
    "Read-only: list Inference configured models and explain the pricing.",
    "Read-only: list Inference configured models. Tell me about another question.",
    "Read-only: which Inference model is best?",
    "Read-only: show Stratex balance.",
    "Read-only: list Cortex property registry historical incidents.",
    "Read-only: show Memora memories.",
    "Read-only: list Inference configured models then create a task.",
    "Read-only: show Sentinel stored count of open findings and close them.",
    "Read-only: show Sentinel stored count of open findings and open Sentinel app.",
    "Read-only: show Stratex demo positions and open Stratex website.",
    "Read-only: open Sentinel findings and count the stored results.",
    "Read-only: can you open Sentinel security findings and count them?",
    "Read-only: show Sentinel stored count and open them.",
    "Read-only: show me their stored open findings.",
    "Read-only: show Inference configured models without contacting it.",
    "Read-only: show Inference configured models. Do not run a model, instead publish it.",
])
def test_direct_skips_uncertain_multiscope_or_action_prompts(prompt):
    assert contracts.validated_explicit_direct_plan(prompt) is None


@pytest.mark.parametrize("peer,query,path,valid", [
    ("inference", "Read-only: List the configured model catalogue in Inference. Do not run models or create tasks.", "/v1/models", True),
    ("inference", "Read-only. Which Inference models are configured?", "/v1/models", False),
    ("sentinel", "Read-only: Tell me Sentinel's stored count of open security findings. Do not run scans or create tasks.", "/api/v1/findings/summary", True),
    ("sentinel", "Read-only: How many stored open Sentinel security findings?", "/api/v1/findings/summary", False),
])
def test_mounted_direct_reads_use_peer_get_and_zero_model_calls(peer, query, path, valid):
    from datetime import datetime, timezone
    from friday.api import server
    model = Model("failure")
    calls = []
    real = httpx.AsyncClient
    def handler(req):
        calls.append((req.method, req.url.path))
        if not valid:
            return httpx.Response(503)
        if peer == "inference":
            return httpx.Response(200, json={"data":[{"id":"fixture-fresh-model"}]})
        assert req.url.params.get("status") == "open"
        return httpx.Response(200, json={"status":"open","source":"memory","assessment_run":False,
           "count":4,"task_id":None,"severity":None,"observed_at":datetime.now(timezone.utc).isoformat()})
    fleet = SimpleNamespace(inference_url="https://inference.invalid", inference_key="fixture",
                            sentinel_url="https://sentinel.invalid", sentinel_key="fixture-sentinel-service-key-123456789")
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
             patch.object(readers.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
            response = TestClient(server.app).post("/api/chat", headers={"x-friday-api-key":"synthetic-owner-key-123456789"}, json={"message":query})
        assert response.status_code == 200, response.text
        assert model.calls == 0 and calls == [("GET",path)]
        body = response.json()
        meta = body["metadata"]
        assert meta["planning_source"] == "validated_explicit_direct_read"
        assert meta["semantic_planning_attempted"] is False
        assert meta["action_authorized"] is False and meta["automatic_retry"] is False
        assert meta["confirmed_read_count"] == int(valid)
        if valid:
            expected = "fixture-fresh-model" if peer=="inference" else "4 stored open finding(s)"
            assert expected in body["reply"]
        else:
            assert "HTTP 503" in body["reply"]
        assert planning.owner_specialist_read_authorized.get() is False
    finally:
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
@pytest.mark.parametrize("prompt", [
    "Read-only: list Inference models.",
    "Read-only: list Inference configured models and VyralX stored views.",
    "Please give me a read-only view of Inference configured models.",
    "What models could you use?",
])
async def test_uncertain_requests_still_use_semantic_planner(prompt):
    model = Model("clarify")
    with patch.object(planning,"execute_discovered_read_plan",side_effect=AssertionError("must not execute unclear plan")):
        result = await planning.SpecialistSemanticPlanner(model).plan_and_read(
            object(), prompt, owner_read_authorized=True,
        )
    assert model.calls == 1
    assert result["metadata"]["semantic_disposition"] == "clarify"
    assert not result["metadata"]["success"] and not result["metadata"]["action_authorized"]


@pytest.mark.asyncio
async def test_direct_owner_authorization_is_not_inferred_from_read_only_words():
    model = Model("failure")
    with patch.object(planning,"execute_discovered_read_plan",side_effect=AssertionError("owner not verified")):
        result = await planning.SpecialistSemanticPlanner(model).plan_and_read(
           object(),"Read-only: List Inference configured models.",owner_read_authorized=False)
    assert model.calls == 0 and result["metadata"]["semantic_disposition"] == "denied"

@pytest.mark.parametrize("prompt", [
    "Read-only: open Sentinel findings and count the stored results.",
    "Read-only: can you open Sentinel security findings and count them?",
    "Read-only: show Sentinel stored count of open findings and open Sentinel app.",
    "Read-only: show Sentinel stored count and open them.",
    "Read-only: show Stratex demo positions and open Stratex website.",
])
def test_imperative_open_still_rejected_by_outage_resolver(prompt):
    assert contracts.validated_explicit_fallback(prompt) is None
