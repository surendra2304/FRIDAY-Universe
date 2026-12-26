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
    ("Morning FRIDAY! Are you around?", "english", "presence"),
    ("Afternoon!", "english", "greeting"),
    ("Evening, Friday. How have you been?", "english", "greeting"),
    ("Friday, morning, are you still with me?", "english", "presence"),
    ("Good day, FRIDAY. How are things?", "english", "greeting"),
    ("Morning, Friday, ela unnavu?", "telugu", "greeting"),
    ("Friday, evening, did you get my message?", "english", "presence"),
    ("నమస్తే ఫ్రైడే!", "telugu", "greeting"),
    ("FRIDAY, ఉన్నావా?", "telugu", "presence"),
    ("hey friday ela unnav", "telugu", "greeting"),
    ("friday unnavaa?", "telugu", "presence"),
    ("How have you been lately, Friday?", "english", "greeting"),
    ("How is everything going?", "english", "greeting"),
    ("Are you still around?", "english", "presence"),
    ("హలో ఫ్రైడే, ఇవాళ ఎలా ఉన్నావు?", "telugu", "greeting"),
    ("Hey Friday, ee roju ela unnara?", "telugu", "greeting"),
    ("ఏంటి సంగతి ఫ్రైడే?", "telugu", "greeting"),
])
def test_varied_whole_contact_turns(message, language, kind):
    assert contact.match_contact_turn(message) == contact.ContactTurn(language, kind)


@pytest.mark.parametrize("message", [
    "Hey FRIDAY, show Futuris latest forecast",
    "Morning FRIDAY! Are you around? Open my browser.",
    "Morning shift begins at seven",
    "Afternoon, Friday, show Stratex balance",
    "Good day to download files",
    "Evening, are you still around? Delete my files.",
    "Morning, Friday, how are things with IntelX?",
    "Day, FRIDAY",
    "Are you there? Open my browser.",
    "How are you doing with IntelX research?",
    "How is it going with the Forge build?",
    "How are you doing today? Open Firefox.",
    "What is up with the account balance?",
    "Hi, delete all files", "Who are you?", "Hi, who are you?",
    "Can you hear me and run a scan?", "hi, I need help with my interview",
    "hey friday can you list models", "hey friday\\nshow Stratex balance",
    "hello with an extra unsupported request", "hello there, what is my balance?",
    "How have you been with Forge build?",
    "Hey FRIDAY, ela unnavu? open browser",
    "Hey FRIDAY, how are you? Open Firefox.",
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
             patch.object(server, "_record_contact_history", AsyncMock()), \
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
             patch.object(server, "_record_contact_history", AsyncMock()), \
             patch.object(server, "agent", SimpleNamespace(llm=None)):
            response = TestClient(server.app).post("/api/chat", json={"message": message})
        assert response.status_code == 200, response.text
        body = response.json()
        meta = body["metadata"]
        assert meta["automatic_retry"] is False
        if is_contact:
            # Response-only contact never waits on the legacy begin/finalize
            # history awaits. The separate test below exercises its local queue.
            assert meta["success"] is True
            assert not meta.get("timeout")
            assert meta["response_only_greeting"] is True and meta["tool_dispatch"] is False
            begin.assert_not_awaited()
            finish.assert_not_awaited()
        else:
            assert meta["success"] is False and meta["timeout"] is True
            assert meta["outcome_unknown"] is True
            assert "outcome is unknown" in body["reply"]
            assert "tool_dispatch" not in meta
    finally:
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
async def test_actual_contact_reply_does_not_wait_for_stalled_history(monkeypatch):
    from collections import deque
    from friday.api import server

    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(server, "_conversation_history", deque(maxlen=100))
    monkeypatch.setattr(server, "_conversation_lock", asyncio.Lock())
    monkeypatch.setattr(server, "_history_pending_sync", {})
    monkeypatch.setattr(server, "_contact_history_task", None)
    monkeypatch.setattr(server, "_begin_conversation_entry", AsyncMock(side_effect=_fail))
    monkeypatch.setattr(server, "_finalize_conversation_entry", AsyncMock(side_effect=_fail))
    monkeypatch.setattr(server, "_dispatch_command", AsyncMock(side_effect=_fail))
    monkeypatch.setattr(server, "_chat_timeout_seconds", lambda: 0.05)
    release_history = asyncio.Event()
    writes = []

    async def stalled_history(entry, update=False):
        assert update is True
        writes.append(entry.id)
        await release_history.wait()

    monkeypatch.setattr(server, "_persist_history_entry", stalled_history)
    seen = []

    class Provider:
        def generate(self, messages, tools):
            assert tools == [] and len(messages) == 2
            seen.append(messages[-1].content)
            reply = ("హాయ్! చెప్పు." if contact.match_contact_turn(messages[-1].content).language == "telugu"
                     else "Hey! How's your morning going?")
            return SimpleNamespace(content=reply, tool_calls=[])

    monkeypatch.setattr(server, "agent", SimpleNamespace(llm=Provider()))
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    messages = [
        "Hey FRIDAY, how’s it going?",
        "How have you been lately, Friday?",
        "Are you still around?",
        "హలో ఫ్రైడే, ఇవాళ ఎలా ఉన్నావు?",
        "Hey Friday, ee roju ela unnara?",
    ]
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                     base_url="http://testserver") as client:
            for message in messages:
                response = await asyncio.wait_for(client.post("/api/chat", json={"message": message}), 2.5)
                assert response.status_code == 200
                meta = response.json()["metadata"]
                assert meta["success"] is True and meta["tool_dispatch"] is False
                assert meta["history_local_status"] == "recorded"
                assert meta["history_durability"] == "unverified"
                assert meta["history_sync_queued"] is True
            assert seen == messages
            assert len(writes) == 1
            assert len(server._history_pending_sync) == len(messages)
            assert [row.user_input for row in reversed(server._conversation_history)] == messages
            assert all(row.status == "success" and row.friday_reply for row in server._conversation_history)
            assert all(row.metadata["history_durability"] == "unverified"
                       for row in server._conversation_history)
    finally:
        release_history.set()
        if server._contact_history_task is not None:
            await asyncio.wait_for(server._contact_history_task, 1)
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
async def test_actual_contact_slow_provider_and_history_do_not_queue_retries(monkeypatch):
    from collections import deque
    from friday.api import server

    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(contact, "_REPLY_DEADLINE", 0.02)
    monkeypatch.setattr(server, "_conversation_history", deque(maxlen=100))
    monkeypatch.setattr(server, "_conversation_lock", asyncio.Lock())
    monkeypatch.setattr(server, "_history_pending_sync", {})
    monkeypatch.setattr(server, "_contact_history_task", None)
    monkeypatch.setattr(server, "_dispatch_command", AsyncMock(side_effect=_fail))
    release_provider = threading.Event()
    release_history = asyncio.Event()
    provider_calls, writes = [], []

    class SlowProvider:
        def generate(self, messages, tools):
            provider_calls.append(messages[-1].content)
            release_provider.wait(2)
            return SimpleNamespace(content="SYNTHETIC LATE ANSWER", tool_calls=[])

    async def stalled_history(entry, update=False):
        writes.append(entry.id)
        await release_history.wait()

    monkeypatch.setattr(server, "agent", SimpleNamespace(llm=SlowProvider()))
    monkeypatch.setattr(server, "_persist_history_entry", stalled_history)
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                     base_url="http://testserver") as client:
            messages = ["How is everything going?", "Are you still around?"]
            for message in messages:
                response = await asyncio.wait_for(client.post("/api/chat", json={"message": message}), 2.5)
                body = response.json()
                assert response.status_code == 200 and body["metadata"]["success"] is True
                assert body["metadata"]["greeting_source"] == "local_persona_fallback"
                assert body["metadata"]["history_durability"] == "unverified"
                assert body["metadata"]["tool_dispatch"] is False
                assert "SYNTHETIC LATE ANSWER" not in body["reply"]
            assert len(provider_calls) == len(writes) == 1
            assert len(server._history_pending_sync) == 2
    finally:
        release_provider.set()
        release_history.set()
        if contact._pending_generation is not None:
            await asyncio.wait_for(contact._pending_generation, 2)
        if server._contact_history_task is not None:
            await asyncio.wait_for(server._contact_history_task, 1)
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
async def test_contact_never_evicts_pending_action_history(monkeypatch):
    from collections import deque
    from friday.api import server

    queue = {f"action-{i}": SimpleNamespace(id=f"action-{i}") for i in range(1000)}
    original = set(queue)
    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(server, "_conversation_history", deque(maxlen=100))
    monkeypatch.setattr(server, "_conversation_lock", asyncio.Lock())
    monkeypatch.setattr(server, "_history_pending_sync", queue)
    monkeypatch.setattr(server, "_contact_history_task", None)
    persistence = AsyncMock(side_effect=_fail)
    monkeypatch.setattr(server, "_persist_history_entry", persistence)
    monkeypatch.setattr(server, "agent", SimpleNamespace(llm=None))
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                     base_url="http://testserver") as client:
            response = await client.post("/api/chat", json={"message": "Hey Friday, are you there?"})
        assert response.status_code == 200
        meta = response.json()["metadata"]
        assert meta["history_local_status"] == "recorded"
        assert meta["history_durability"] == "unverified"
        assert meta["history_sync_queued"] is False
        assert set(queue) == original
        persistence.assert_not_awaited()
    finally:
        server.app.dependency_overrides.pop(control, None)


@pytest.mark.asyncio
async def test_time_salutation_actual_ingress_keeps_generic_dispatch_separate(monkeypatch):
    from friday.api import server
    from friday.memory.memora_client import memora_client
    from friday.proactive import morning_brief

    monkeypatch.setattr(contact, "_pending_generation", None)
    monkeypatch.setattr(memora_client, "recall_memories", _fail)
    monkeypatch.setattr(morning_brief, "maybe_deliver_morning_brief", _fail)
    monkeypatch.setattr(server, "_record_contact_history", AsyncMock())
    monkeypatch.setattr(server, "agent", SimpleNamespace(llm=None))
    monkeypatch.setattr(server, "_chat_timeout_seconds", lambda: 0.02)
    generic = AsyncMock(side_effect=lambda *args,**kwargs: None)
    async def stalled(*args, **kwargs):
        await asyncio.sleep(2)
    generic.side_effect = stalled
    monkeypatch.setattr(server, "execute_command", generic)
    control = server._require_control_access
    server.app.dependency_overrides[control] = lambda: None

    positives = [
        ("Morning FRIDAY! Are you around?", "english"),
        ("Afternoon, Friday, how is everything going?", "english"),
        ("Evening, Friday. How have you been?", "english"),
        ("Good day, Friday, did you get my message?", "english"),
        ("Friday, morning, are you still with me?", "english"),
        ("Morning Friday, ela unnavu?", "telugu"),
        ("నమస్కారం ఫ్రైడే! ఎలా ఉన్నావు?", "telugu"),
    ]
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                     base_url="http://testserver") as client:
            for message,language in positives:
                response=await asyncio.wait_for(client.post("/api/chat",json={"message":message}),2.5)
                assert response.status_code==200
                meta=response.json()["metadata"]
                assert meta["success"] is True and not meta.get("timeout")
                assert meta["reply_language"]==language
                assert contact._telugu(response.json()["reply"])==(language=="telugu")
                assert meta["tool_dispatch"] is False and meta["action_authorized"] is False
                assert meta["greeting_source"]=="local_persona_fallback"
            generic.assert_not_awaited()
            # No actual generic task: the stub times out. Composite requests
            # must not be silently converted to a tool-free greeting.
            for message in ("Morning FRIDAY! Are you around? Open my browser.",
                            "Afternoon Friday, show a forecast.",
                            "Evening shift begins at seven."):
                response=await client.post("/api/chat",json={"message":message})
                assert response.status_code==200
                meta=response.json()["metadata"]
                assert meta["timeout"] is True and meta["outcome_unknown"] is True
                assert meta["automatic_retry"] is False and "tool_dispatch" not in meta
            assert generic.await_count==3
    finally:
        server.app.dependency_overrides.pop(control,None)


@pytest.mark.asyncio
async def test_exact_deployed_grammar_reproduces_live_generic_timeout(monkeypatch):
    """Replay the old grammar only, with no provider, memory, dispatch or network."""
    import importlib.util
    import os
    import sys
    from pathlib import Path
    from friday.api import server

    fixture=os.environ.get("FRIDAY_DEPLOYED_CONTACT_FIXTURE")
    if not fixture:
        pytest.skip("exact deployed fixture is provided by the native review workflow")
    spec=importlib.util.spec_from_file_location("_deployed_contact_fixture",Path(fixture))
    baseline=importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules,spec.name,baseline)
    spec.loader.exec_module(baseline)
    prompt="Morning FRIDAY! Are you around?"
    assert baseline.match_contact_turn(prompt) is None
    assert contact.match_contact_turn(prompt)==contact.ContactTurn("english","presence")
    monkeypatch.setattr(contact,"match_contact_turn",baseline.match_contact_turn)
    monkeypatch.setattr(server,"_chat_timeout_seconds",lambda:0.02)
    async def stalled(*args,**kwargs):
        await asyncio.sleep(2)
    generic=AsyncMock(side_effect=stalled)
    monkeypatch.setattr(server,"execute_command",generic)
    control=server._require_control_access
    server.app.dependency_overrides[control]=lambda:None
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                     base_url="http://testserver") as client:
            response=await client.post("/api/chat",json={"message":prompt})
        assert response.status_code==200
        assert response.json()["metadata"]["timeout"] is True
        assert response.json()["metadata"]["outcome_unknown"] is True
        assert "This chat timed out" in response.json()["reply"]
        assert generic.await_count==1
    finally:
        server.app.dependency_overrides.pop(control,None)
