"""Browser scope issuance and actual ASGI chat; all provider and peer work synthetic."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import json
import time

import httpx
from fastapi.testclient import TestClient

from friday.agent import specialist_result_reads
from friday.api import owner_read_session
from friday.routing.specialist_semantic_planner import owner_specialist_read_authorized

KEY = "synthetic-owner-key-123456789"


def _client():
    from friday.api import server
    return server, TestClient(server.app)


def _mint(client, *, explicit=True):
    return client.get("/api/control/session", headers={"x-friday-api-key": KEY} if explicit else {})


def _headers(body):
    return {"x-friday-control-token": body["token"],
            "x-friday-owner-read-token": body["owner_read_token"]}


def test_actual_mint_explicit_key_only_and_scope_validation():
    server, client = _client()
    with patch.object(server, "_control_secret", return_value=KEY), \
         patch.object(server, "_control_secret_is_usable", return_value=True), \
         patch.object(server, "_origin_allowed", return_value=True), \
         patch.object(server, "_live_settings", return_value=SimpleNamespace(require_api_key_on_loopback=False)), \
         patch.dict(server.os.environ, {"RENDER": ""}):
        good = _mint(client)
        assert good.status_code == 200 and "no-store" in good.headers["cache-control"]
        body = good.json()
        assert owner_read_session.owner_read_token_valid(body["owner_read_token"], KEY, body["token"])
        assert not server._control_token_valid(body["owner_read_token"], KEY)
        assert body["owner_read_token"] != body["token"]
        # Existing loopback mode can mint an ordinary control capability, but
        # absent/wrong key can never mint this owner-evidence capability.
        for hdr in ({}, {"x-friday-api-key": "wrong-key"}):
            legacy = client.get("/api/control/session", headers=hdr)
            assert legacy.status_code in (200, 401)
            assert "owner_read_token" not in legacy.json()
        # Proof is not accepted by exact retained-history authorization.
        denied = client.get("/api/v1/conversation/history?limit=1", headers=_headers(body))
        assert denied.status_code == 401


def test_forged_expired_wrong_session_rejected_before_command_dispatch():
    server, client = _client()
    with patch.object(server, "_control_secret", return_value=KEY), \
         patch.object(server, "_control_secret_is_usable", return_value=True), \
         patch.object(server, "_origin_allowed", return_value=True), \
         patch.object(server, "execute_command", AsyncMock(side_effect=AssertionError("invalid proof dispatched"))) as dispatched:
        body = _mint(client).json()
        proof = body["owner_read_token"]
        alternate, _ = server._mint_control_token(KEY)
        # Make a different still-valid control token by advancing issuance
        # time, then restore real time before verifying the request.
        with patch.object(server.time, "time", return_value=time.time() + 1):
            alternate, _ = server._mint_control_token(KEY)
        assert alternate != body["token"]
        with patch.object(owner_read_session.time, "time", return_value=time.time() - 310):
            expired, _ = owner_read_session.mint_owner_read_token(KEY, body["token"], int(time.time()) + 1200)
        for headers in (
            {"x-friday-control-token": body["token"], "x-friday-owner-read-token": proof[:-1] + ("0" if proof[-1] != "0" else "1")},
            {"x-friday-control-token": alternate, "x-friday-owner-read-token": proof},
            {"x-friday-control-token": body["token"], "x-friday-owner-read-token": expired},
            {"x-friday-owner-read-token": proof},
            {"x-friday-control-token": body["token"], "x-friday-owner-read-token": "invalid"},
        ):
            r = client.post("/api/chat", headers=headers, json={"message":"What is the balance in Stratex?"})
            assert r.status_code == 401, r.text
        assert not dispatched.called


class Model:
    def __init__(self, ops):
        self.ops = ops
        self.calls = 0

    def generate(self, messages, tools):
        assert tools == []
        self.calls += 1
        return SimpleNamespace(content=json.dumps({"disposition":"read","operations":self.ops}), tool_calls=[])


def test_actual_owner_text_chat_partial_evidence_and_malformed_plan():
    server, client = _client()
    calls = []
    real = httpx.AsyncClient
    def handler(req):
        calls.append((req.method, req.url.path))
        if req.url.path == "/v1/models":
            return httpx.Response(200, json={"data":[{"id":"fixture-model-a"},{"id":"fixture-model-b"}]})
        return httpx.Response(404, json={})
    fleet = SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="fixture",
                            inference_url="https://inference.invalid", inference_key="fixture")
    model = Model([{"capability_id":"stratex.demo_snapshot","arguments":{}},
                   {"capability_id":"inference.catalogue","arguments":{}}])
    with patch.object(server, "_control_secret", return_value=KEY), \
         patch.object(server, "_control_secret_is_usable", return_value=True), \
         patch.object(server, "_origin_allowed", return_value=True), \
         patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
         patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
         patch.object(server, "agent", SimpleNamespace(llm=model)), \
         patch.object(server, "fleet_client", fleet), \
         patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
        body = _mint(client).json()
        # A scoped private evidence turn may not substitute a demo wallet
        # for an unspecified current Stratex balance, even in a mixed plan.
        wrong = client.post("/api/chat", headers=_headers(body),
                            json={"message":"What is the current Stratex balance, and which models are in Inference?"})
        assert wrong.status_code==200 and wrong.json()["metadata"]["semantic_disposition"]=="clarify"
        assert calls==[]
        # Explicit typed demo evidence and independently named catalogue
        # preserve the existing partial-success/provenance semantics.
        r = client.post("/api/chat", headers=_headers(body),
                        json={"message":"What is the current Stratex demo balance; which configured models are in Inference?"})
        assert r.status_code == 200, r.text
        result = r.json()
        assert result["metadata"]["semantic_disposition"] == "read", result
        assert result["metadata"]["partial_success"] is True
        assert result["metadata"]["action_authorized"] is False
        assert "HTTP 404" in result["reply"] and "fixture-model-a" in result["reply"]
        assert "not live provider serving proof" in result["reply"]
        assert set(calls) == {("GET","/v1/models"), ("GET","/v1/friday/supervision/demo-snapshot")}
        assert "no-store" in r.headers["cache-control"]
        assert owner_specialist_read_authorized.get() is False
        # An invalid second operation rejects the entire plan before any GET.
        calls.clear()
        model.ops.append({"capability_id":"stratex.demo_snapshot","arguments":{"url":"https://untrusted.invalid"}})
        r = client.post("/api/chat", headers=_headers(body), json={"message":"What did Stratex and Inference report?"})
        assert r.status_code == 200 and r.json()["metadata"]["semantic_disposition"] == "clarify"
        assert calls == []
        # Existing no-contact veto is earlier than model selection.
        n = model.calls
        r = client.post("/api/chat", headers=_headers(body), json={"message":"Show Stratex balance without contacting it."})
        assert r.status_code == 200 and r.json()["metadata"]["success"] is False
        assert model.calls == n and not calls


def test_ordinary_chat_and_legacy_auth_remain_unscoped():
    server, client = _client()
    async def inspect_scope(*args, **kwargs):
        return {"reply":"ordinary conversation fixture","metadata":{"owner_evidence":owner_specialist_read_authorized.get()}}
    with patch.object(server, "_control_secret", return_value=KEY), \
         patch.object(server, "_control_secret_is_usable", return_value=True), \
         patch.object(server, "_origin_allowed", return_value=True), \
         patch.object(server, "_reply_public_text_turn", side_effect=inspect_scope) as public_reply, \
         patch.object(server, "_reply_scoped_text_read", side_effect=inspect_scope) as scoped_reply, \
         patch.object(server, "execute_command", AsyncMock(side_effect=AssertionError("non-full-key chat cannot enter private dispatch"))) as command_reply:
        body = _mint(client).json()
        for hdr, message in ((_headers(body),"How are you today?"),
                             ({"x-friday-control-token":body["token"]},"What is Stratex reporting?")):
            r = client.post("/api/chat", headers=hdr, json={"message":message})
            assert r.status_code == 200 and r.json()["reply"] == "ordinary conversation fixture"
            assert r.json()["metadata"]["owner_evidence"] is False
        public_reply.assert_awaited_once()
        scoped_reply.assert_awaited_once()
        command_reply.assert_not_awaited()
