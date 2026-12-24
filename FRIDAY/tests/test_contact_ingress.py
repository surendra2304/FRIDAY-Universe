"""Actual text ingress contact behavior; synthetic providers/peer fixtures only."""
import asyncio
import json
import threading
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from friday.persona import contact
from friday.agent import specialist_result_reads


@pytest.mark.parametrize("message,language,kind", [
    ("Hey FRIDAY, are you there?", "english", "presence"),
    ("Friday, are you around?", "english", "presence"),
    ("Can you hear me, FRIDAY?", "english", "presence"),
    ("Hey there FRIDAY!", "english", "greeting"),
    ("FRIDAY, what's up?", "english", "greeting"),
    ("Good morning, FRIDAY.", "english", "greeting"),
    ("నమస్తే ఫ్రైడే!", "telugu", "greeting"),
    ("FRIDAY, ఉన్నావా?", "telugu", "presence"),
    ("hey friday ela unnav", "telugu", "greeting"),
    ("friday unnavaa?", "telugu", "presence"),
])
def test_varied_whole_contact_turns(message, language, kind):
    assert contact.match_contact_turn(message) == contact.ContactTurn(language, kind)


@pytest.mark.parametrize("message", [
    "Hey FRIDAY, show Futuris latest forecast",
    "Are you there? Open my browser.",
    "How are you doing with IntelX research?",
    "How is it going with the Forge build?",
    "How are you doing today? Open Firefox.",
    "What is up with the account balance?",
    "Hi, delete all files", "Who are you?", "Hi, who are you?",
    "Can you hear me and run a scan?", "hi, I need help with my interview",
    "hey friday can you list models", "hey friday\\nshow Stratex balance",
    "hello with an extra unsupported request", "hello there, what is my balance?",
])
def test_composite_or_identity_request_never_contact(message):
    assert contact.match_contact_turn(message) is None


def _fail(*_, **__):
    raise AssertionError("unexpected private memory, fleet or action dispatch")


def test_actual_chat_contact_uses_tool_free_current_turn_only(monkeypatch):
    from friday.api import server
    from friday.memory.memora_client import memora_client
    from friday.proactive import morning_brief
    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(memora_client, "recall_memories", _fail)
    monkeypatch.setattr(morning_brief, "maybe_deliver_morning_brief", _fail)
    examples = {
        "Hey FRIDAY, are you there?": "Yep, I'm here! What's up?",
        "Hey there FRIDAY!": "Hey! How's your day going?",
        "Can you hear me, Friday?": "I got your message. What’s up?",
        "నమస్తే ఫ్రైడే": "హాయ్! ఎలా ఉన్నావు?",
        "hey friday ela unnav": "బాగున్నాను! నువ్వు ఎలా ఉన్నావు?",
        "friday unnavaa?": "ఉన్నాను! చెప్పు.",
    }
    seen = []

    class ConversationProvider:
        def generate(self, messages, tools):
            assert tools == []
            assert len(messages) == 2
            prompt, user = (m.content for m in messages)
            assert "casual friend" in prompt
            assert "No identity expansion" in prompt
            assert "never claim you heard audio" in prompt
            assert user in examples
            seen.append(user)
            language = contact.match_contact_turn(user).language
            assert ("Telugu script" if language == "telugu" else "English only") in prompt
            return SimpleNamespace(content=examples[user], tool_calls=[])

    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=ConversationProvider())), \
             patch.object(server, "fleet_client", SimpleNamespace()), \
             patch.object(server, "autonomous_controller", SimpleNamespace(detect_agent_directive=_fail)):
            for message, expected in examples.items():
                result = TestClient(server.app).post("/api/chat", json={"message": message})
                assert result.status_code == 200, result.text
                result = result.json()
                assert result["reply"] == expected
                meta = result["metadata"]
                assert meta["greeting_source"] == "model" and meta["action_authorized"] is False
                assert meta["tool_dispatch"] is False and meta["proactive_memory"] is False
                assert meta["reply_language"] == contact.match_contact_turn(message).language
                assert "specialist agents" not in result["reply"]
    finally:
        server.app.dependency_overrides.pop(control, None)
    assert seen == list(examples)


def test_actual_chat_greeting_prefix_does_not_swallow_semantic_read(monkeypatch):
    from friday.api import server
    now = datetime.now(timezone.utc)
    calls = []
    real = httpx.AsyncClient
    class SemanticProvider:
        def generate(self, messages, tools):
            assert tools == []
            assert "Catalogue:" in messages[0].content
            return SimpleNamespace(content=json.dumps({
                "disposition":"read","operations":[{"capability_id":"futuris.latest_result","arguments":{}}],
            }),tool_calls=[])
    def handler(req):
        calls.append((req.method, req.url.path, req.headers.get("X-API-Key")))
        return httpx.Response(200,json={"status":"found","selection":"latest_produced_by_as_of",
            "prediction_is_not_authorization":True,"executable_commands":[],
            "forecast":{"forecast_id":"fixture-f","target":"synthetic forecast","as_of":(now-timedelta(hours=1)).isoformat(),
                        "status":"active","data_status":"recorded","evidence_class":"synthetic","evidence_class_recorded":True,"prediction":3,
                        "range_lower":2,"range_upper":4,"probability":0.75,"horizon_seconds":3600,"expires_at":now.isoformat()},
            "resolution":{"status":"pending"},"evaluation":{"status":"not_evaluated"}})
    fleet = SimpleNamespace(futuris_url="https://futuris.invalid",futuris_key="generic-fixture",futuris_owner_read_key="owner-fixture")
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server,"_control_secret",return_value="synthetic-owner-key-123456789"), \
             patch.object(server,"_origin_allowed",return_value=True), \
             patch.object(server,"_control_secret_is_usable",return_value=True), \
             patch.object(server,"_begin_conversation_entry",AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
             patch.object(server,"_finalize_conversation_entry",AsyncMock()), \
             patch.object(server,"agent",SimpleNamespace(llm=SemanticProvider())), \
             patch.object(server,"fleet_client",fleet), \
             patch.object(specialist_result_reads.httpx,"AsyncClient",side_effect=lambda **kw: real(transport=httpx.MockTransport(handler),**kw)):
            result = TestClient(server.app).post("/api/chat",headers={"x-friday-api-key":"synthetic-owner-key-123456789"},
                                                json={"message":"Hey FRIDAY, what is Futuris latest forecast?"})
        assert result.status_code == 200, result.text
        body = result.json()
        assert body["metadata"]["confirmed_read_count"] == 1
        assert body["metadata"]["action_authorized"] is False
        assert "response_only_greeting" not in body["metadata"]
        assert calls == [("GET","/v1/friday/forecasts/latest","owner-fixture")]
    finally:
        server.app.dependency_overrides.pop(control,None)


@pytest.mark.asyncio
async def test_slow_contact_falls_back_with_no_retry_or_late_reuse(monkeypatch):
    monkeypatch.setattr(contact,"_pending_generation",None)
    monkeypatch.setattr(contact,"_REPLY_DEADLINE",0.02)
    release = threading.Event()
    calls = []
    class SlowProvider:
        def generate(self, messages, tools):
            calls.append(messages[-1].content)
            release.wait(1)
            return SimpleNamespace(content="SYNTHETIC LATE ANSWER",tool_calls=[])
    provider = SlowProvider()
    try:
        first = await contact.reply_contact("Hey FRIDAY, are you there?", contact.ContactTurn("english","presence"), provider, "Fixture")
        second = await contact.reply_contact("Hi", contact.ContactTurn("english","greeting"), provider, "Fixture")
        assert first["metadata"]["greeting_source"] == second["metadata"]["greeting_source"] == "local_persona_fallback"
        assert "SYNTHETIC LATE ANSWER" not in first["reply"] + second["reply"]
        assert len(calls) == 1
    finally:
        release.set()
        await asyncio.wait_for(contact._pending_generation,1)


@pytest.mark.asyncio
@pytest.mark.parametrize("answer,tools,language", [
    ("Hello! నమస్తే!", [], "english"),
    ("Hello, how are you?", [], "telugu"),
    ("I'm FRIDAY — Fully Responsive Intelligent Digital Assistant for You.", [], "english"),
    ("I can hear you clearly!", [], "english"),
    ("Hey", [{"name":"synthetic action"}], "english"),
])
async def test_malformed_tool_or_bilingual_reply_uses_truthful_fallback(monkeypatch, answer, tools, language):
    monkeypatch.setattr(contact,"_pending_generation",None)
    provider = SimpleNamespace(generate=lambda *args,**kw: SimpleNamespace(content=answer,tool_calls=tools))
    result = await contact.reply_contact("Hi",contact.ContactTurn(language,"presence"),provider,"Fixture")
    assert result["metadata"]["greeting_source"] == "local_persona_fallback"
    assert result["metadata"]["action_authorized"] is False
    assert result["metadata"]["proactive_memory"] is False
    assert result["reply"] != answer
    assert contact._telugu(result["reply"]) == (language=="telugu")


@pytest.mark.parametrize("phase", ["persist_begin", "persist_finalize"])
@pytest.mark.parametrize("message,is_contact", [
    ("Hey FRIDAY, how’s it going?", True),
    ("How are you doing today, Friday?", True),
    ("Hey FRIDAY, show Futuris latest forecast", False),
])
def test_actual_chat_deadline_distinguishes_contact_only_from_unknown_action(
    monkeypatch, phase, message, is_contact
):
    from friday.api import server
    if phase == "persist_finalize" and not is_contact:
        # A generic action must not be sent even in this synthetic fixture.
        # The dispatch stub returns an unconfirmed ordinary result; timeout
        # while persisting it cannot prove whether a real dispatch occurred.
        monkeypatch.setattr(server, "_dispatch_command", AsyncMock(return_value={
            "reply": "synthetic route result", "metadata": {"success": True}
        }))
    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(server, "_chat_timeout_seconds", lambda: 0.05)
    async def stalled(*args, **kwargs):
        await asyncio.sleep(10)
    begin = AsyncMock(side_effect=stalled) if phase == "persist_begin" else AsyncMock(
        return_value=SimpleNamespace(id="fixture")
    )
    finish = AsyncMock(side_effect=stalled) if phase == "persist_finalize" else AsyncMock()
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        with patch.object(server, "_begin_conversation_entry", begin), \
             patch.object(server, "_finalize_conversation_entry", finish), \
             patch.object(server, "agent", SimpleNamespace(llm=None)):
            response = TestClient(server.app).post("/api/chat", json={"message": message})
        assert response.status_code == 200, response.text
        body = response.json()
        meta = body["metadata"]
        assert meta["success"] is False and meta["timeout"] is True
        assert meta["automatic_retry"] is False
        assert meta["outcome_unknown"] is (not is_contact)
        if is_contact:
            assert meta["response_only_greeting"] is True and meta["tool_dispatch"] is False
            assert "No action was requested" in body["reply"]
            assert "dispatched action" not in body["reply"]
        else:
            assert "outcome is unknown" in body["reply"]
            assert "tool_dispatch" not in meta
    finally:
        server.app.dependency_overrides.pop(control, None)
