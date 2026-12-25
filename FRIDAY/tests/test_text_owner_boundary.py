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
        return SimpleNamespace(content=json.dumps({"disposition":self.disposition,"reply":self.reply}),tool_calls=[{"name":"forbidden"}] if self.tool_calls else [])


@pytest.fixture
def harness():
    import friday.memory.memora_client as memora_module
    import friday.memory.hygiene as hygiene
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
def test_owner_natural_language_read_without_specialist_name_uses_typed_model(harness,headers):
    h=harness;h.model.disposition="read"
    auth=scoped_headers() if headers=="scoped" else {"x-friday-api-key":SECRET}
    r=h.client.post("/api/chat",headers=auth,json={"message":"How many positions are currently open?"})
    assert r.status_code==200,r.text
    body=r.json()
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
