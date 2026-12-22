"""Actual instant SSE route: never mix provider outputs or invent completion."""
import json
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api import instant_routes as routes


def frames(client, no_cache=True):
    response=client.post("/v1/instant/stream",json={"prompt":"synthetic question","no_cache":no_cache})
    assert response.status_code==200
    result=[json.loads(line.removeprefix("data: ")) for line in response.text.splitlines() if line.startswith("data: ")]
    assert result and result[-1]["done"] is True
    assert sum(frame["done"] is True for frame in result)==1
    return result


@pytest.fixture
def client():
    app=FastAPI()
    app.include_router(routes.instant_router)
    return TestClient(app)


def stub(monkeypatch, outcomes):
    calls=[]
    closed=[]
    async def stream(provider, request, stage_name):
        calls.append((provider,request.model,stage_name))
        try:
            for item in outcomes[provider]:
                if isinstance(item,Exception):
                    raise item
                yield item
        finally:
            closed.append(provider)
    monkeypatch.setattr(routes.model_gateway,"stream",stream)
    return calls,closed


def test_normal_groq_terminal_once(client,monkeypatch):
    calls,closed=stub(monkeypatch,{"groq":["Hello"," ", "నమస్కారం"]})
    rows=frames(client)
    assert "".join(row.get("token","") for row in rows)=="Hello నమస్కారం"
    assert rows[-1]=={"token":"","done":True}
    assert [c[0] for c in calls]==closed==["groq"]


@pytest.mark.parametrize("first",[[],[" ","\n"],[RuntimeError("private exception")],[None]])
def test_before_text_safe_single_alternate(client,monkeypatch,first):
    calls,closed=stub(monkeypatch,{"groq":first,"gemini":["Alternate answer"]})
    rows=frames(client)
    assert "".join(row.get("token","") for row in rows)=="Alternate answer"
    assert rows[-1]=={"token":"","done":True}
    assert [c[0] for c in calls]==closed==["groq","gemini"]
    assert calls[1][1]=="gemini-3.6-flash"


@pytest.mark.parametrize("bad",[RuntimeError("private provider exception"),None])
def test_partial_does_not_mix_provider_text_or_claim_success(client,monkeypatch,bad):
    calls,closed=stub(monkeypatch,{"groq":["Partial answer",bad]})
    rows=frames(client)
    assert rows[0]["token"]=="Partial answer"
    assert rows[-1]["code"]=="partial_stream" and rows[-1]["partial"] is True
    assert "private provider exception" not in str(rows)
    assert [c[0] for c in calls]==closed==["groq"]


def test_all_empty_is_terminal_failure_and_next_request_recovers(client,monkeypatch):
    calls,closed=stub(monkeypatch,{"groq":[],"gemini":[" ","\t"]})
    rows=frames(client)
    assert len(rows)==1 and rows[0]["code"]=="empty_or_unavailable_stream"
    assert rows[0]["partial"] is False and "token" not in rows[0]
    assert [c[0] for c in calls]==closed==["groq","gemini"]
    stub(monkeypatch,{"groq":["Recovered"]})
    assert frames(client)[0]["token"]=="Recovered"


def test_grounding_path_has_one_terminal_frame(client,monkeypatch):
    monkeypatch.setattr(routes.perf_cache,"get_grounded_answer",lambda _: "Synthetic grounded answer")
    calls,_=stub(monkeypatch,{})
    assert frames(client,no_cache=False)==[{"token":"Synthetic grounded answer","done":True,"source":"instant_grounding"}]
    assert calls==[]
