"""Mounted text/owner ingress boundary; synthetic model, peer and memory only."""
from __future__ import annotations

from contextlib import ExitStack
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from friday.agent import specialist_result_reads
from friday.api import server
from friday.api.owner_read_session import mint_owner_read_token

SECRET="synthetic-owner-key-123456789"
MARKER="SYNTHETIC_PRIVATE_OWNER_NOTE_DO_NOT_DISCLOSE"


class FixtureModel:
    def __init__(self, disposition="conversation", reply="Binary search halves a sorted interval.", *, tools=False):
        self.disposition=disposition;self.reply=reply;self.calls=[];self.tool_calls=tools

    def generate(self,messages,tools):
        self.calls.append((tuple(x.content for x in messages),tools))
        assert tools==[]
        if "existing-result reads" in messages[0].content:
            return SimpleNamespace(content=json.dumps({"disposition":self.disposition if self.disposition!="owner_required" else "action","operations":[
                {"capability_id":"stratex.demo_snapshot","arguments":{}}
            ] if self.disposition=="read" else []}),tool_calls=[])
        if "contact turn" in messages[0].content:
            return SimpleNamespace(content="Hey, good to see you!",tool_calls=[])
        return SimpleNamespace(content=json.dumps({"disposition":self.disposition,"reply":"" if self.disposition=="owner_required" else self.reply}),tool_calls=[{"name":"forbidden"}] if self.tool_calls else [])


@pytest.fixture
def harness():
    import friday.memory.memora_client as memora_module
    import friday.memory.hygiene as hygiene
    from friday.persona import public_text
    calls={"memory":[],"generic":[],"peer":[],"history":[]}
    def recall(*a,**kw):
        calls["memory"].append("recall")
        return [{"content_text":MARKER}]
    def record(*a,**kw):
        calls["memory"].append("record")
        return {"status":"stored","id":"synthetic-memory-id","cloud":True}
    def other(*a,**kw):
        calls["memory"].append("mutation")
        return {"status":"corrected","id":"synthetic-memory-id","cloud":True}
    memory=SimpleNamespace(recall_memories=recall,record_fact=record,forget_fact=other,
                           correct_fact=other,record_owner_correction_async=other)
    def generic(*a,**kw):
        calls["generic"].append("agent")
        return SimpleNamespace(content=MARKER,metadata={"success":True})
    async def begin(*a,**kw):
        calls["history"].append("begin")
        return SimpleNamespace(id="fixture")
    async def contact_history(*a,**kw):
        calls["history"].append("contact")
    real=httpx.AsyncClient
    def peer(req):
        calls["peer"].append((req.method,req.url.path))
        return httpx.Response(404,json={})
    model=FixtureModel()
    fleet=SimpleNamespace(stratex_url="https://stratex.invalid",stratex_key="fixture")
    control=server._require_control_access
    server.app.dependency_overrides[control]=lambda:None
    with ExitStack() as stack:
        for obj,name,value in [
            (server,"_control_secret",lambda:SECRET),(server,"_control_secret_is_usable",lambda _:True),
            (server,"_origin_allowed",lambda *_:True),
            (server,"_begin_conversation_entry",begin),(server,"_finalize_conversation_entry",AsyncMock()),
            (server,"_record_contact_history",contact_history),(server,"agent",SimpleNamespace(llm=model,process_message=generic)),
            (server,"fleet_client",fleet),(memora_module,"memora_client",memory),
            (public_text,"_public_primary_provider",lambda provider:provider),
            (public_text,"_PUBLIC_BUDGET",public_text.PublicBudget()),
            (hygiene,"is_memory_noise",lambda _:False),(hygiene,"is_experience_hit",lambda _:False),
        ]:stack.enter_context(patch.object(obj,name,value))
        stack.enter_context(patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw:real(transport=httpx.MockTransport(peer),**kw)))
        try:
            yield SimpleNamespace(calls=calls,model=model,client=TestClient(server.app))
        finally:
            server.app.dependency_overrides.pop(control,None)


def scoped_headers():
    control,expires=server._mint_control_token(SECRET)
    proof,_=mint_owner_read_token(SECRET,control,expires)
    return {"x-friday-control-token":control,"x-friday-owner-read-token":proof}


@pytest.mark.parametrize("question", ["Who is your boss?", "Remember: my synthetic notebook is blue.",
    "What is my favorite color?", "Read-only: show Stratex balance.", "Please explain binary search."])
def test_guest_generic_chat_never_invokes_private_backend_or_history(harness,question):
    h=harness
    h.model.disposition="owner_required" if "binary search" not in question and "boss" not in question else "conversation"
    res=h.client.post("/api/chat",headers={"x-friday-control-token":"legacy-fixture"},json={"message":question})
    assert res.status_code==200,res.text
    assert MARKER not in res.text
    assert h.calls=={"memory":[],"generic":[],"peer":[],"history":[]}
    assert h.model.calls
    assert all(len(messages)==2 and tools==[] for messages,tools in h.model.calls)
    if "binary search" in question:assert "halves a sorted interval" in res.json()["reply"]
    assert res.json()["metadata"]["action_authorized"] is False


def test_guest_contact_is_dynamic_and_does_not_persist_owner_history(harness):
    r=harness.client.post("/api/chat",json={"message":"Hey FRIDAY, are you there?"})
    assert r.status_code==200,r.text
    assert "Hey, good to see you" in r.json()["reply"]
    assert harness.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


def test_legacy_direct_command_does_not_read_owner_memory(harness):
    r=harness.client.post("/api/command",headers={"x-friday-control-token":"legacy-fixture"},
                          json={"command":"Who is your boss?"})
    assert r.status_code==200,r.text
    assert MARKER not in r.text
    assert harness.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


@pytest.mark.parametrize("headers",["scoped","raw"])
def test_owner_natural_language_financial_read_respects_scoped_versus_raw_authority(harness,headers):
    h=harness;h.model.disposition="read"
    auth=scoped_headers() if headers=="scoped" else {"x-friday-api-key":SECRET}
    r=h.client.post("/api/chat",headers=auth,json={"message":"How many positions are currently open?"})
    assert r.status_code==200,r.text
    body=r.json()
    if headers=="scoped":
        assert body["metadata"]["semantic_disposition"]=="clarify"
        assert body["metadata"]["action_authorized"] is False
        assert h.calls["peer"]==[]
        r=h.client.post("/api/chat",headers=auth,json={"message":"How many Stratex demo positions are currently open?"})
        assert r.status_code==200,r.text
        body=r.json()
    # The legacy full-key owner path remains unchanged. Scoped evidence
    # authority requires the explicit supported Stratex demo source.
    assert body["metadata"]["semantic_disposition"]=="read"
    assert body["metadata"]["action_authorized"] is False
    assert "HTTP 404" in body["reply"]
    assert h.calls["peer"]==[("GET","/v1/friday/supervision/demo-snapshot")]
    assert h.calls["generic"]==[] and h.calls["memory"]==[]
    assert "no-store" in r.headers["cache-control"]


def test_scoped_owner_read_token_never_mutates_memory(harness):
    h=harness;h.model.disposition="action"
    r=h.client.post("/api/chat",headers=scoped_headers(),json={"message":"Remember: my synthetic notebook is blue."})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["action_authorized"] is False
    assert h.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


def test_explicit_owner_memory_semantics_remain_available(harness):
    h=harness;h.model.disposition="action"
    r=h.client.post("/api/chat",headers={"x-friday-api-key":SECRET},
                    json={"message":"Remember: my synthetic notebook is blue."})
    assert r.status_code==200,r.text
    assert h.calls["memory"]==["record"]
    assert h.calls["peer"]==[] and h.calls["generic"]==[]
    assert r.json()["metadata"]["memory_store"] is True


def test_invalid_scoped_proof_rejects_before_model(harness):
    headers=scoped_headers();headers["x-friday-owner-read-token"]="invalid"
    r=harness.client.post("/api/chat",headers=headers,json={"message":"What is the current status?"})
    assert r.status_code==401
    assert harness.calls=={"memory":[],"generic":[],"peer":[],"history":[]}
    assert not harness.model.calls


def test_guest_model_tool_proposal_cannot_trigger_dispatch(harness):
    harness.model.tool_calls=True
    r=harness.client.post("/api/chat",json={"message":"Please explain binary search."})
    assert r.status_code==200,r.text
    assert r.json()["metadata"]["action_authorized"] is False
    assert r.json()["metadata"]["success"] is False
    assert harness.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


@pytest.mark.parametrize("question", [
    "Forget my synthetic notebook.", "Actually, my synthetic notebook is green.",
    "My goal this week is synthetic practice.", "I finished my goal.",
    "Consolidate your memories.", "What do you remember about me?",
])
@pytest.mark.parametrize("scope", ["guest","scoped"])
def test_unauthorized_memory_operations_never_reach_backend(harness,question,scope):
    h=harness;h.model.disposition="owner_required"
    headers=scoped_headers() if scope=="scoped" else {}
    r=h.client.post("/api/chat",headers=headers,json={"message":question})
    assert r.status_code in (200,401,403),r.text
    assert MARKER not in r.text
    assert h.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


@pytest.mark.asyncio
async def test_stalled_model_slot_never_queues_or_reuses_and_recovers():
    import asyncio
    import threading
    from friday.core.model_call_slot import ModelBusy, SingleModelCall
    slot=SingleModelCall("fixture-slot")
    started=threading.Event();release=threading.Event();finished=threading.Event()
    called=[]
    def late():
        called.append("late");started.set()
        try:
            release.wait(5)
            return "late result"
        finally:
            finished.set()
    try:
        with pytest.raises(asyncio.TimeoutError):
            await slot.call(late,timeout=0.02)
        assert started.is_set()
        for _ in range(5):
            with pytest.raises(ModelBusy):
                await slot.call(lambda:called.append("forbidden"),timeout=0.01)
        assert called==["late"]
        release.set()
        assert await asyncio.to_thread(finished.wait,1)
        for _ in range(100):
            try:
                fresh=await slot.call(lambda:"fresh result",timeout=1)
                break
            except ModelBusy:
                await asyncio.sleep(0.01)
        else:
            pytest.fail("model slot did not recover")
        assert fresh=="fresh result"
    finally:
        release.set()


@pytest.mark.asyncio
async def test_cancelled_model_waiter_cannot_release_running_thread():
    import asyncio
    import threading
    from friday.core.model_call_slot import ModelBusy, SingleModelCall
    slot=SingleModelCall("fixture-cancel")
    started=threading.Event();release=threading.Event()
    def late():
        started.set();release.wait(5);return "late"
    task=asyncio.create_task(slot.call(late,timeout=10))
    try:
        assert await asyncio.to_thread(started.wait,1)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):await task
        with pytest.raises(ModelBusy):await slot.call(lambda:"must not queue",timeout=0.01)
        release.set()
        for _ in range(100):
            try:
                assert await slot.call(lambda:"new",timeout=1)=="new"
                break
            except ModelBusy:
                await asyncio.sleep(0.01)
        else:pytest.fail("model slot did not recover")
    finally:
        release.set()


def test_legacy_websocket_text_command_never_reaches_owner_memory(harness):
    with patch.object(server, "_require_control_access_ws", AsyncMock()):
        with harness.client.websocket_connect("/api/ws/voice") as ws:
            ws.send_json({"type":"command","command":"Who is your boss?"})
            result=ws.receive_json()
    assert result["type"]=="voice_reply"
    assert MARKER not in result["reply"]
    assert result["metadata"]["action_authorized"] is False
    assert harness.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


def test_scoped_owner_ordinary_conversation_is_tool_free_and_dynamic(harness):
    h=harness;h.model.disposition="conversation"
    r=h.client.post("/api/chat",headers=scoped_headers(),json={"message":"Explain binary search."})
    assert r.status_code==200,r.text
    assert "halves a sorted interval" in r.json()["reply"]
    assert r.json()["metadata"]["action_authorized"] is False
    assert h.calls=={"memory":[],"generic":[],"peer":[],"history":[]}


def test_explicit_key_direct_command_retains_owner_memory(harness):
    h=harness;h.model.disposition="action"
    r=h.client.post("/api/command",headers={"x-friday-api-key":SECRET},
                    json={"command":"Remember: my synthetic notebook is blue."})
    assert r.status_code==200,r.text
    assert h.calls["memory"]==["record"] and r.json()["metadata"]["memory_store"] is True


@pytest.mark.asyncio
async def test_model_slot_preserves_current_context_never_crosses_owner_to_guest():
    from contextvars import ContextVar
    from friday.core.model_call_slot import SingleModelCall, ModelBusy
    import asyncio
    import threading
    scope=ContextVar("fixture_owner_scope",default="guest")
    slot=SingleModelCall("fixture-context")
    entered=threading.Event();release=threading.Event()
    def owner():
        assert scope.get()=="owner-A"
        entered.set();release.wait(5)
        return scope.get()
    token=scope.set("owner-A")
    task=asyncio.create_task(slot.call(owner,timeout=5))
    scope.reset(token)
    try:
        assert await asyncio.to_thread(entered.wait,1)
        with pytest.raises(ModelBusy):await slot.call(scope.get,timeout=0.1)
        assert scope.get()=="guest"
        release.set()
        assert await task=="owner-A"
        assert await slot.call(scope.get,timeout=1)=="guest"
    finally:
        release.set()


def test_public_primary_is_single_configured_attempt_no_fallback(monkeypatch):
    from friday.persona import public_text
    from friday.core import config
    from friday.llm.gemini_provider import GeminiLLMProvider
    from friday.llm.fallback_chain_provider import ExhaustionFailoverProvider
    primary=GeminiLLMProvider(api_key="synthetic-fixture-key",credential_pool=None,
                             model="gemini-3.6-flash",max_tokens=2048,max_retries=5)
    fallback=GeminiLLMProvider(api_key="unused-fixture-key",credential_pool=None,
                              model="different-model",max_tokens=2048)
    monkeypatch.setattr(config,"get_settings",lambda:SimpleNamespace(llm_provider="gemini",gemini_model="gemini-3.6-flash",llm_model="gemini-3.6-flash"))
    restricted=public_text._public_primary_provider(ExhaustionFailoverProvider(primary,fallback))
    assert restricted is not primary and restricted is not fallback
    assert restricted.model==primary.model and restricted.max_retries==0 and restricted.credential_pool is None
    assert restricted.max_tokens==512 and restricted.thinking_level=="low"
    assert primary.max_retries==5
    primary.model="unreviewed-fallback"
    with pytest.raises(RuntimeError):public_text._public_primary_provider(primary)
    with pytest.raises(RuntimeError):public_text._public_primary_provider(SimpleNamespace())


def test_public_budget_reserves_at_most_4_per_minute_24_hourly_48_daily():
    from friday.persona.public_text import PublicBudget
    now=[0.0]; budget=PublicBudget(clock=lambda:now[0])
    for _ in range(6):
        for _ in range(4):budget.reserve()
        with pytest.raises(RuntimeError):budget.reserve()
        now[0]+=61
    with pytest.raises(RuntimeError):budget.reserve()
    now[0]=7200
    for _ in range(6):
        for _ in range(4):budget.reserve()
        now[0]+=61
    now[0]=12000
    with pytest.raises(RuntimeError):budget.reserve()
    now[0]=86401
    budget.reserve()


@pytest.mark.parametrize("name", [
    "agent_fleet.css","agent_fleet.js","api_client.js","app.js","conversation_history.js",
    "dashboard.html","dashboard_new.html","friday_character.js","index.html","memory_panel.js",
    "rsvp.html","task_card.js","voice_module.js","voice_system.js","workflow_canvas.js",
])
def test_exact_legacy_frontend_assets_remain_available(name):
    assert TestClient(server.app).get("/static/"+name).status_code==200


@pytest.mark.parametrize("name", ["server.py","owner_read_session.py","stratex_aggregate_receipt.py",
                                  ".env","credentials.md","__pycache__/server.pyc",
                                  "%2e%2e/server.py","dashboard.html/../server.py"])
def test_static_mount_does_not_serve_source_or_hidden_paths(name):
    assert TestClient(server.app).get("/static/"+name).status_code in (403,404)


def test_modern_root_route_is_independent_of_legacy_static_allowlist():
    r=TestClient(server.app).get("/")
    assert r.status_code==200 and r.headers.get("x-friday-surface")=="friday-ai"
