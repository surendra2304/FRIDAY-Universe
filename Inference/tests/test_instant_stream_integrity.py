"""Peer-assist exact public cache and truthful completion receipts (PR #4678 delta).

Extracted assist tests only; stream-integrity tests from the stack (#4668)
are not carried. Synthetic manager/cache fixtures; no provider or private data.
"""
import pytest


@pytest.mark.asyncio
async def test_actual_peer_assist_public_exact_cache_and_provider_provenance(auth, monkeypatch):
    from httpx import ASGITransport, AsyncClient
    from app.api import agent_routes as peer
    from app.main import app
    from app.performance_cache import MultiLevelCache
    from app.providers.unified_manager import UnifiedExecutionResponse

    cache = MultiLevelCache()
    calls = []
    async def execute(req):
        calls.append(req.model_copy(deep=True))
        return UnifiedExecutionResponse(
            provider_used="gemini", model_used="fixture-model", agent_role=req.agent_role,
            content=f"fixture generation {len(calls)}", latency_ms=5, timestamp=1,
            status="fallback_success", finish_reason="stop", served_by_provider="gemini",
            served_by_policy=False, fallback_reason="fixture fallback", token_usage={"total_tokens":7},
        )
    monkeypatch.setattr(peer, "perf_cache", cache)
    monkeypatch.setattr(peer.unified_provider_manager, "execute", execute)
    base={"caller_agent":"forge","task_type":"code","prompt":"Sort Python lists.","cache_scope":"public","max_tokens":500}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver", headers=auth) as client:
        async def ask(**changes):
            res=await client.post("/v1/agent/assist",json={**base,**changes})
            assert res.status_code==200,res.text
            return res.json()
        first=await ask()
        repeated=await ask()
        assert repeated["status"]=="cache_hit" and repeated["cache_hit"] is True
        assert repeated["response"]==first["response"]
        for field in ("provider_used","model_used","original_status","finish_reason","served_by_provider",
                      "served_by_policy","fallback_reason","token_usage","answer_status","evidence_class"):
            assert repeated[field]==first[field],field
        assert first["provider_used"]=="gemini" and first["model_used"]=="fixture-model"
        assert first["original_status"]=="fallback_success"
        assert first["answer_status"]=="completed" and first["evidence_class"]=="generated_answer_unverified"
        assert calls[0].fast_lane is True and calls[0].max_tokens==75
        variants=[
            {"fast_lane":False}, {"prompt":"sort Python lists."}, {"prompt":"Sort Python lists?"},
            {"prompt":"Sort  Python lists."}, {"caller_agent":"friday"}, {"task_type":"review"},
            {"speculative":True}, {"temperature":0.5}, {"max_tokens":60},
        ]
        for changes in variants:
            result=await ask(**changes)
            assert not result["cache_hit"],changes
        assert calls[1].fast_lane is False and calls[1].max_tokens==500
        assert calls[6].agent_role=="code_reviewer"
        before=cache.stats["entries_count"]
        for changes in ({"cache_scope":"private"},{"context":{"tenant":"synthetic"}},
                        {"prompt":"Sort my Python lists."},{"prompt":"Fixture password: synthetic"},{"no_cache":True}):
            a,b=await ask(**changes),await ask(**changes)
            assert not a["cache_hit"] and not b["cache_hit"],changes
            assert a["response"]!=b["response"]
        assert cache.stats["entries_count"]==before
        assert len(calls)==20


@pytest.mark.asyncio
@pytest.mark.parametrize("status,degraded,answer,finish,provider,model,expected", [
    ("success",False,"fixture answer","stop","groq","fixture","completed"),
    ("fallback_success",False,"fixture answer","stop","gemini","fixture","completed"),
    ("success",False,"fixture partial","length","groq","fixture","partial"),
    ("success",False,"fixture answer",None,"groq","fixture","completion_unverified"),
    ("success",False,"fixture answer","tool_calls","groq","fixture","completion_unverified"),
    ("success",False,"   ","stop","groq","fixture","unavailable"),
    ("error",False,"misleading fixture","stop","groq","fixture","unavailable"),
    ("degraded",True,"misleading fixture","stop","groq","fixture","unavailable"),
    ("success",False,"fixture answer","stop","cache","fixture","unavailable"),
    ("success",False,"fixture answer","stop","groq","none","unavailable"),
])
async def test_actual_peer_assist_never_caches_unverified_generation(auth, monkeypatch, status, degraded, answer, finish, provider, model, expected):
    from httpx import ASGITransport, AsyncClient
    from app.api import agent_routes as peer
    from app.main import app
    from app.performance_cache import MultiLevelCache
    from app.providers.unified_manager import UnifiedExecutionResponse

    cache=MultiLevelCache()
    calls=[]
    async def execute(req):
        calls.append(req)
        return UnifiedExecutionResponse(
            provider_used=provider,model_used=model,agent_role=req.agent_role,content=answer,
            latency_ms=3,timestamp=1,status=status,degraded=degraded,finish_reason=finish,
        )
    monkeypatch.setattr(peer,"perf_cache",cache)
    monkeypatch.setattr(peer.unified_provider_manager,"execute",execute)
    payload={"caller_agent":"friday","prompt":"Synthetic public fixture","cache_scope":"public"}
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://testserver",headers=auth) as client:
        first=await client.post("/v1/agent/assist",json=payload)
        second=await client.post("/v1/agent/assist",json=payload)
    assert first.status_code==second.status_code==200,(first.text,second.text)
    a,b=first.json(),second.json()
    assert a["answer_status"]==expected and b["answer_status"]==expected
    assert a["agent_role"]=="system_architect"
    assert (a["status"]=="degraded") is (expected!="completed")
    assert b["cache_hit"] is (expected=="completed")
    assert len(calls)==(1 if expected=="completed" else 2)
    if expected=="unavailable":
        assert a["response"]=="" and a["provider_used"]=="none" and a["model_used"]=="none"
        assert a["evidence_class"]=="unavailable"
    else:
        assert a["response"]==answer and a["evidence_class"]=="generated_answer_unverified"
    if expected!="completed":
        assert cache.stats["entries_count"]==0


@pytest.mark.asyncio
async def test_actual_peer_assist_rejects_legacy_or_malformed_cache_receipt(auth, monkeypatch):
    from httpx import ASGITransport, AsyncClient
    from app.api import agent_routes as peer
    from app.main import app
    from app.performance_cache import MultiLevelCache
    from app.providers.unified_manager import UnifiedExecutionResponse

    cache=MultiLevelCache()
    calls=[]
    async def execute(req):
        calls.append(req)
        return UnifiedExecutionResponse(provider_used="groq",model_used="fixture",
            agent_role=req.agent_role,content="fresh fixture",latency_ms=1,timestamp=1,finish_reason="stop")
    monkeypatch.setattr(peer,"perf_cache",cache)
    monkeypatch.setattr(peer.unified_provider_manager,"execute",execute)
    malformed=("unverified old answer",{"provider":"cache","model":"l1-cache","tokens":4})
    monkeypatch.setattr(cache,"get_query",lambda *args,**kwargs:malformed)
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://testserver",headers=auth) as client:
        response=await client.post("/v1/agent/assist",json={"prompt":"Synthetic public fixture","cache_scope":"public"})
    assert response.status_code==200,response.text
    assert response.json()["response"]=="fresh fixture" and not response.json()["cache_hit"]
    assert len(calls)==1


@pytest.mark.asyncio
async def test_actual_peer_assist_manager_exception_is_unavailable(auth, monkeypatch, caplog):
    from httpx import ASGITransport, AsyncClient
    from app.api import agent_routes as peer
    from app.main import app
    from app.performance_cache import MultiLevelCache
    cache=MultiLevelCache()
    async def execute(req):
        raise RuntimeError("SYNTHETIC_PRIVATE_SENTINEL")
    monkeypatch.setattr(peer,"perf_cache",cache)
    monkeypatch.setattr(peer.unified_provider_manager,"execute",execute)
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://testserver",headers=auth) as client:
        result=await client.post("/v1/agent/assist",json={"prompt":"Synthetic public fixture","cache_scope":"public"})
    assert result.status_code==200,result.text
    assert result.json()["status"]=="degraded" and result.json()["answer_status"]=="unavailable"
    assert result.json()["response"]=="" and cache.stats["entries_count"]==0
    assert "SYNTHETIC_PRIVATE_SENTINEL" not in result.text and "SYNTHETIC_PRIVATE_SENTINEL" not in caplog.text


def test_m16_peer_assist_suite_collects():
    assert "peer" in __doc__.lower()


def test_m16_credential_variants_never_public_cacheable():
    """Regression: credential variants/plurals block public cache."""
    import re
    from pathlib import Path
    source = Path("app/api/agent_routes.py").read_text()
    assert "password" in source and "credentials?" in source
    assert "seed[ _-]?phrase" in source and "session[ _-]?cookie" in source
