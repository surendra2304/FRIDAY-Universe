"""Owner exact history recall is private, deterministic and bounded in actual HTTP chat."""
from collections import deque
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
from fastapi.testclient import TestClient
from friday.api import server, activity_stream
from friday.api.chat_history_lookup import history_intent, exact_history_reply, private_recall_authorized

KEY="synthetic-recall-owner-key"
PROMPT="Quote my immediately preceding message in this chat exactly. Read-only; do not use web search or create tasks."
CANON="What was my immediately previous message in this chat? Quote it exactly. No web search or external sources."
PRIOR="Synthetic prior\n  exact message!"

@pytest.mark.parametrize("prompt",[PROMPT,CANON,"Quote exactly my preceding message.","Repeat the previous message I sent.","My last message in this chat, quote it.","What did I say immediately before this?","FRIDAY, tell me my preceding question."])
def test_natural_read_forms(prompt):
    rows=[SimpleNamespace(id="current",user_input=prompt),SimpleNamespace(id="previous",user_input=PRIOR)]
    assert history_intent(prompt)
    result=exact_history_reply(prompt,rows,"current")
    assert result["metadata"]["exact_quote"]==PRIOR
    assert result["metadata"]["semantic_memory_used"] is False

@pytest.mark.parametrize("prompt",["Tell me how to quote my last message in an email.","Explain the previous message format.","The last message in this chat was interesting.","What is the previous message schema?"])
def test_non_recall_does_not_capture_unrelated_queries(prompt):
    assert not history_intent(prompt)

@pytest.mark.parametrize("prompt",[PROMPT+" Then create a task.",PROMPT+" But send it to someone.","Quote my last message from email.","Quote my second last message.","Quote my first message.","Quote my last message containing my password.","Quote my last message in another chat."])
def test_unsafe_or_older_requests_never_quote(prompt):
    assert history_intent(prompt)
    result=exact_history_reply(prompt,[SimpleNamespace(id="current",user_input=prompt),SimpleNamespace(id="previous",user_input=PRIOR)],"current")
    assert not result["metadata"]["success"]
    assert PRIOR not in result["reply"] and "exact_quote" not in result["metadata"]

def test_authorization_before_hydration_and_no_legacy_token():
    with patch.object(server,"_control_secret",return_value=KEY), patch.object(server,"_ensure_history_hydrated",AsyncMock()) as hydrate, patch.object(server,"_begin_conversation_entry",AsyncMock()) as begin, patch.object(server.agent,"process_message",side_effect=AssertionError("brain must not run")):
        client=TestClient(server.app)
        token,_=server._mint_control_token(KEY)
        for headers in ({},{"X-FRIDAY-API-Key":"wrong"},{"X-FRIDAY-Control-Token":token}):
            response=client.post("/api/chat",json={"message":PROMPT},headers=headers)
            assert response.status_code==401,response.text
            assert "no-store" in response.headers["cache-control"]
            assert PRIOR not in response.text
        response=client.post("/api/command",json={"command":PROMPT},headers={"X-FRIDAY-API-Key":KEY})
        assert response.status_code==401
        hydrate.assert_not_awaited();begin.assert_not_awaited()

@pytest.mark.parametrize("prompt",[PROMPT,CANON])
def test_actual_owner_chat_no_semantic_peer_or_activity_leak(prompt):
    prior=server.ConversationEntry(id="fixture-prior",user_input=PRIOR,friday_reply="fixture",status="success")
    with patch.object(server,"_control_secret",return_value=KEY), patch.object(server,"_conversation_history",deque([prior])), patch.object(server,"_ensure_history_hydrated",AsyncMock()), patch.object(server,"_persist_history_entry",AsyncMock()), patch.object(server.agent,"process_message",side_effect=AssertionError("brain must not run")), patch.object(activity_stream,"emit") as emit:
        response=TestClient(server.app).post("/api/chat",json={"message":prompt,"history":[{"message":"fabricated"}]},headers={"X-FRIDAY-API-Key":KEY})
        assert response.status_code==200,response.text[:500]
        assert "no-store" in response.headers["cache-control"]
        answer=response.json()
        assert answer["metadata"]["exact_quote"]==PRIOR
        assert answer["metadata"]["semantic_memory_used"] is False
        assert answer["metadata"]["external_search_used"] is False
        assert "fabricated" not in answer["reply"]
        emit.assert_not_called()
    assert private_recall_authorized.get() is False
