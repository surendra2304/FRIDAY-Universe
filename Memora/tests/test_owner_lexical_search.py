"""Actual owner-search ASGI route, synthetic SQLite only, no provider calls."""
import asyncio
import importlib
import threading
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from weakref import WeakSet

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker
from apps.api.routers.v1_memories import router
from core.identity.service import IdentityService
from storage.relational.models import MemoryRecord, MemoryType, LifecycleState

lane = importlib.import_module("core.memory.owner_lexical_search")
hybrid = importlib.import_module("core.memory.search_service")
HEADERS = {"X-Agent-Name": "friday", "Authorization": "Bearer synthetic-test-friday"}
URL = "/v1/memories/owner-search"


def _app(monkeypatch):
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV", "0")
    monkeypatch.setenv("FRIDAY_API_KEY", "synthetic-test-friday")
    monkeypatch.setenv("INTELX_API_KEY", "synthetic-test-intelx")
    monkeypatch.setenv("MEMORA_MASTER_KEY", "")
    monkeypatch.setenv("MEMORA_DELEGATIONS", "")
    monkeypatch.setattr(lane, "_pending", None)
    monkeypatch.setattr(lane, "_pending_started", 0.0)
    monkeypatch.setattr(lane, "_detached", None)
    monkeypatch.setattr(lane, "_abandoned", WeakSet())
    app = FastAPI()
    app.include_router(router)
    return app


def _record(db, ns, owner, content, **kwargs):
    record = MemoryRecord(namespace_id=ns.id, owner_id=owner.id,
                          memory_type=MemoryType.EPISODIC, content_text=content,
                          confidence=.9, importance=.8,
                          lifecycle_state=kwargs.pop("lifecycle_state", LifecycleState.ACTIVE),
                          **kwargs)
    db.add(record)
    db.commit()
    return record.id


def test_owner_search_real_route_scope_and_empty(test_db, monkeypatch, caplog):
    caplog.set_level('INFO', logger=lane.logger.name)
    from fastapi.testclient import TestClient
    app = _app(monkeypatch)
    f = IdentityService.register_agent(test_db, "friday")
    ns = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    other = IdentityService.register_agent(test_db, "intelx")
    foreign_ns = IdentityService.get_namespace_by_path(test_db, "memora://intelx/private")
    good = _record(test_db, ns, f, "Synthetic deployment runbook checklists.")
    _record(test_db, ns, f, "Synthetic deployment-only note.")
    other_id = _record(test_db, foreign_ns, other, "Foreign deployment runbook.")
    _record(test_db, ns, f, "Other tenant deployment runbook.", tenant_id="foreign")
    _record(test_db, ns, f, "Superseded deployment runbook.", lifecycle_state=LifecycleState.SUPERSEDED)
    _record(test_db, ns, f, "Expired deployment runbook.", expires_at=datetime.now(timezone.utc)-timedelta(days=1))
    tampered_id = _record(test_db, ns, f, "Tampered deployment runbook.", provenance={"hmac_signature":"bogus"})
    monkeypatch.setattr(lane, "SessionLocal", sessionmaker(bind=test_db.get_bind()))
    def forbidden(*a, **k):
        raise AssertionError("hybrid/external path called")
    monkeypatch.setattr(hybrid.SearchService, "hybrid_search", forbidden)
    monkeypatch.setattr(hybrid, "EmbeddingGenerator", forbidden)
    monkeypatch.setattr(hybrid.GraphService, "get_graph_neighbors", forbidden)
    with TestClient(app) as c:
        r = c.get(URL, params={"q":"deployment runbook"}, headers=HEADERS)
        assert r.status_code == 200, r.text
        assert [x["id"] for x in r.json()] == [good], r.text
        assert r.json()[0]["owner_name"] == "friday"
        assert r.json()[0]["semantic_score"] == 0 and r.json()[0]["graph_boost"] == 0
        r = c.get(URL, params={"q":"deployment runbook"}, headers={"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-test-intelx"})
        assert r.status_code == 200 and [x["id"] for x in r.json()] == [other_id]
        assert r.json()[0]["owner_name"] == "intelx"
        r = c.get(URL, params={"q":"absent phrase"}, headers=HEADERS)
        assert r.status_code == 200 and r.json() == []
        r = c.get(URL, params={"q":"deployment runbook"})
        assert r.status_code == 401
        monkeypatch.setenv("MEMORA_DELEGATIONS", "friday>intelx:read")
        r = c.get(URL, params={"q":"deployment runbook"}, headers={**HEADERS,"X-On-Behalf-Of":"intelx"})
        assert r.status_code == 403
        r = c.get(URL, params={"q":"%"}, headers=HEADERS)
        assert r.status_code == 422
    receipts = [x.getMessage() for x in caplog.records if "memora_owner_lexical_receipt" in x.getMessage()]
    assert any("status=200 reason=matched count=1" in x for x in receipts)
    assert any("status=200 reason=completed_empty count=0" in x for x in receipts)
    assert any("status=422 reason=invalid_query count=0" in x for x in receipts)
    assert all(private not in " ".join(receipts) for private in ("deployment", "runbook", "Synthetic", "friday", good))
    assert tampered_id not in caplog.text


async def _pending_case(monkeypatch, disconnect):
    app = _app(monkeypatch)
    started = threading.Event()
    release = threading.Event()
    finished = threading.Event()
    calls = []
    monkeypatch.setattr(lane, "READ_DEADLINE_SECONDS", .04)
    def held(actor, query, limit, score, purpose):
        calls.append(actor)
        if len(calls) == 1:
            started.set()
            try: release.wait(2)
            finally: finished.set()
        return []
    monkeypatch.setattr(lane, "_read", held)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        first = asyncio.create_task(c.get(URL, params={"q":"runbook"}, headers=HEADERS))
        assert await asyncio.to_thread(started.wait, 1)
        if disconnect:
            first.cancel()
            try: await first
            except asyncio.CancelledError: pass
        else:
            timed = await first
            assert timed.status_code == 503
            assert timed.json()["detail"]["reason"] == "owner_lexical_read_deadline"
        assert not finished.is_set()
        second = await c.get(URL, params={"q":"runbook"},
            headers={"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-test-intelx"})
        assert second.status_code == 503 and second.json()["detail"]["reason"] == "owner_lexical_read_in_progress"
        assert calls == ["friday"]
        release.set()
        assert await asyncio.to_thread(finished.wait, 1)
        for _ in range(30):
            if lane._pending is None: break
            await asyncio.sleep(.01)
        recovered = await c.get(URL, params={"q":"runbook"},
            headers={"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-test-intelx"})
        assert recovered.status_code == 200 and recovered.json() == []
        assert calls == ["friday","intelx"]


def test_deadline_does_not_release_worker_or_cross_owner(monkeypatch):
    asyncio.run(_pending_case(monkeypatch, False))


def test_disconnect_does_not_release_worker_or_cross_owner(monkeypatch):
    asyncio.run(_pending_case(monkeypatch, True))


def test_store_error_does_not_become_empty_or_leak(monkeypatch, caplog):
    caplog.set_level('INFO', logger=lane.logger.name)
    from fastapi.testclient import TestClient
    app = _app(monkeypatch)
    def broken(*args):
        raise RuntimeError("private fixture details")
    monkeypatch.setattr(lane, "_read", broken)
    with TestClient(app) as c:
        r = c.get(URL, params={"q":"runbook"}, headers=HEADERS)
        assert r.status_code == 503
        assert r.json()["detail"]["reason"] == "owner_lexical_store_unavailable"
        assert "private fixture details" not in r.text
    receipts = [x.getMessage() for x in caplog.records if "memora_owner_lexical_receipt" in x.getMessage()]
    assert receipts == ["memora_owner_lexical_receipt status=503 reason=store_unavailable count=0"]


def test_owner_search_requires_distinct_named_key(monkeypatch):
    from fastapi.testclient import TestClient
    from core.config import settings
    app = _app(monkeypatch)
    calls = []
    def own_read(actor, *args):
        calls.append(actor)
        return []
    monkeypatch.setattr(lane, "_read", own_read)
    monkeypatch.setenv("MEMORA_DELEGATIONS", "friday>intelx:read")
    with TestClient(app) as c:
        def call(headers):
            return c.get(URL, params={"q":"runbook"}, headers=headers)
        assert call({**HEADERS, "X-On-Behalf-Of":"intelx"}).status_code == 403
        assert call({**HEADERS, "X-On-Behalf-Of":"friday"}).status_code == 403
        assert call({**HEADERS, "X-Agent-Name":"intelx"}).status_code == 401
        monkeypatch.setenv("INTELX_API_KEY","")
        assert call({"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-test-intelx"}).status_code == 503
        monkeypatch.setenv("INTELX_API_KEY","synthetic-test-intelx")
        monkeypatch.setenv("MEMORA_MASTER_KEY","fixture-master")
        assert call({**HEADERS,"Authorization":"Bearer fixture-master"}).status_code == 401
        monkeypatch.setenv("MEMORA_MASTER_KEY","synthetic-test-friday")
        assert call(HEADERS).status_code == 401
        monkeypatch.setenv("MEMORA_MASTER_KEY","")
        monkeypatch.setenv("INTELX_API_KEY","synthetic-test-friday")
        assert call(HEADERS).status_code == 401
        monkeypatch.setenv("INTELX_API_KEY","synthetic-test-intelx")
        monkeypatch.setattr(settings,"MEMORA_ENV","development")
        monkeypatch.setenv("ENVIRONMENT","development")
        monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV","1")
        assert call({}).status_code == 401
        monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV","0")
        assert calls == []
        assert call(HEADERS).status_code == 200
        assert call({"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-test-intelx"}).status_code == 200
        assert calls == ["friday","intelx"]


def test_owner_read_policy_denial_is_select_only(test_db, monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy import event
    from storage.relational.models import NamespaceType, MemoryScopeType
    from core.policy.engine import PolicyEngine, metrics_collector

    app = _app(monkeypatch)
    f = IdentityService.register_agent(test_db, "friday")
    other = IdentityService.register_agent(test_db, "intelx")
    private = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    foreign = IdentityService.create_namespace(
        test_db, path="memora://intelx/projects/synthetic",
        ns_type=NamespaceType.PROJECT_PRIVATE, agent_id=other.id,
    )
    good = _record(test_db, private, f, "Synthetic deployment runbook allowed")
    denied = _record(
        test_db, foreign, f, "Synthetic deployment runbook denied",
        scope=MemoryScopeType.SHARED, owner_agent="friday",
    )
    engine = test_db.get_bind()
    monkeypatch.setattr(lane, "SessionLocal", sessionmaker(bind=engine))
    decisions = []
    statements = []
    monkeypatch.setattr(metrics_collector, "record_policy_check", lambda allowed: decisions.append(allowed))

    def capture(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement.strip().upper())

    event.listen(engine, "before_cursor_execute", capture)
    try:
        with TestClient(app) as c:
            r = c.get(URL, params={"q":"deployment runbook"}, headers=HEADERS)
            assert r.status_code == 200, r.text
            assert [x["id"] for x in r.json()] == [good]
        assert decisions.count(False) == 1 and decisions.count(True) == 1
        assert not any(x.startswith(("INSERT","UPDATE","DELETE","MERGE")) for x in statements), statements

        # The portable SELECT-only lane must not weaken ordinary denial events
        # or audit logging. Exercise both paths against the same denied record.
        statements.clear()
        decisions.clear()
        d = PolicyEngine.evaluate_access(
            test_db, actor=f, namespace=foreign, memory_id=denied,
            action="read", log_audit=False,
        )
        assert not d.allowed and d.rule_matched == "RULE_2_PROJECT_MEMBERSHIP_REQUIRED"
        assert decisions == [False]
        assert any(x.startswith("INSERT") and "EVENT_LOG" in x for x in statements)
        test_db.rollback()

        statements.clear()
        decisions.clear()
        d = PolicyEngine.evaluate_access(
            test_db, actor=f, namespace=foreign, memory_id=denied,
            action="read", log_audit=True,
        )
        assert not d.allowed and decisions == [False]
        assert any(x.startswith("INSERT") and "EVENT_LOG" in x for x in statements)
        assert any(x.startswith("INSERT") and "AUDIT" in x for x in statements)
        test_db.rollback()
    finally:
        event.remove(engine, "before_cursor_execute", capture)


def test_owner_unicode_terms_preserve_scope_and_select_only_policy(test_db, monkeypatch):
    from fastapi.testclient import TestClient
    from sqlalchemy import event
    from storage.relational.models import NamespaceType, MemoryScopeType
    from core.policy.engine import metrics_collector

    app = _app(monkeypatch)
    friday = IdentityService.register_agent(test_db, "friday")
    intelx = IdentityService.register_agent(test_db, "intelx")
    private = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    foreign = IdentityService.get_namespace_by_path(test_db, "memora://intelx/private")
    denied_ns = IdentityService.create_namespace(
        test_db, path="memora://intelx/projects/synthetic-unicode",
        ns_type=NamespaceType.PROJECT_PRIVATE, agent_id=intelx.id,
    )
    good = _record(test_db, private, friday, "project నీలం")
    _record(test_db, private, friday, "project నాలం")
    _record(test_db, foreign, intelx, "project నీలం")
    _record(test_db, denied_ns, friday, "project నీలం",
            scope=MemoryScopeType.SHARED, owner_agent="friday")
    engine = test_db.get_bind()
    monkeypatch.setattr(lane, "SessionLocal", sessionmaker(bind=engine))
    decisions, sql = [], []
    monkeypatch.setattr(metrics_collector, "record_policy_check", lambda allowed: decisions.append(allowed))

    def forbidden(*a, **kw):
        raise AssertionError("external retrieval path called")

    monkeypatch.setattr(hybrid.SearchService, "hybrid_search", forbidden)
    monkeypatch.setattr(hybrid, "EmbeddingGenerator", forbidden)
    monkeypatch.setattr(hybrid.GraphService, "get_graph_neighbors", forbidden)

    def capture(conn, cursor, statement, parameters, context, executemany):
        sql.append(statement.strip().upper())

    event.listen(engine, "before_cursor_execute", capture)
    try:
        with TestClient(app) as client:
            for query in ("project నీలం", "నీలం"):
                result = client.get(URL, params={"q": query}, headers=HEADERS)
                assert result.status_code == 200, result.text
                assert [item["id"] for item in result.json()] == [good]
                item = result.json()[0]
                assert item["owner_name"] == "friday"
                assert item["keyword_score"] == 1.0
                assert item["semantic_score"] == item["graph_boost"] == 0
        assert decisions.count(False) == 2 and decisions.count(True) == 2
        assert not any(x.startswith(("INSERT", "UPDATE", "DELETE", "MERGE")) for x in sql), sql
    finally:
        event.remove(engine, "before_cursor_execute", capture)


def _synthetic_owner_result(actor):
    return [{
        "id": f"fixture-{actor}", "namespace_id": "fixture-ns", "owner_name": actor,
        "memory_type": "episodic", "content_text": f"fixture scoped to {actor}",
        "confidence": .9, "importance": .8, "lifecycle_state": "active",
        "final_score": 1.0, "semantic_score": 0.0, "keyword_score": 1.0,
        "graph_boost": 0.0, "match_reasons": ["fixture"],
    }]


@pytest.mark.asyncio
async def test_stalled_owner_read_has_bounded_replacement_and_never_reuses_owner_result(monkeypatch):
    app = _app(monkeypatch)
    clock = [100.0]
    monkeypatch.setattr(lane, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(lane, "READ_DEADLINE_SECONDS", 1.0)
    monkeypatch.setattr(lane, "READ_MAX_AGE_SECONDS", 15.0)
    started = [threading.Event(), threading.Event()]
    release = [threading.Event(), threading.Event()]
    calls = []
    def held(actor, query, limit, score, purpose):
        idx = len(calls)
        calls.append(actor)
        if idx < 2:
            started[idx].set()
            release[idx].wait(5)
        return _synthetic_owner_result(actor)
    monkeypatch.setattr(lane, "_read", held)
    intelx = {"X-Agent-Name": "intelx", "Authorization": "Bearer synthetic-test-intelx"}
    waiters = []
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        try:
            first = asyncio.create_task(c.get(URL, params={"q":"runbook"}, headers=HEADERS))
            waiters.append(first)
            assert await asyncio.to_thread(started[0].wait, 1)
            clock[0] += 16
            second = asyncio.create_task(c.get(URL, params={"q":"runbook"}, headers=intelx))
            waiters.append(second)
            assert await asyncio.to_thread(started[1].wait, 1)
            detached = lane._detached
            assert detached is not None and not detached.done()

            for _ in range(10):
                clock[0] += 16
                response = await c.get(URL, params={"q":"runbook"}, headers=HEADERS)
                assert response.status_code == 503
                assert response.json()["detail"]["reason"] == "owner_lexical_read_capacity_exhausted"
            assert calls == ["friday", "intelx"]

            release[0].set()
            stale = await first
            assert stale.status_code == 503
            assert stale.json()["detail"]["reason"] == "owner_lexical_stale_read"
            assert "fixture scoped" not in stale.text

            # One stale checkout is still pending. Its freed slot permits a
            # fresh, authenticated request; the old IntelX result cannot leak.
            fresh = await c.get(URL, params={"q":"runbook"}, headers=HEADERS)
            assert fresh.status_code == 200, fresh.text
            assert fresh.json()[0]["owner_name"] == "friday"
            assert calls == ["friday", "intelx", "friday"]
            release[1].set()
            stale_second = await second
            assert stale_second.status_code == 503
            assert stale_second.json()["detail"]["reason"] == "owner_lexical_stale_read"
            assert "fixture scoped" not in stale_second.text
            fresh_other = await c.get(URL, params={"q":"runbook"}, headers=intelx)
            assert fresh_other.status_code == 200
            assert fresh_other.json()[0]["owner_name"] == "intelx"
        finally:
            for event in release:
                event.set()
            await asyncio.gather(*waiters, return_exceptions=True)


def test_owner_search_rejects_conflicting_duplicate_header_proofs_before_read(monkeypatch):
    from fastapi.testclient import TestClient
    app = _app(monkeypatch)
    calls=[]
    monkeypatch.setattr(lane, "_read", lambda *args: calls.append(args) or [])
    base=[("X-Agent-Name","friday"),("Authorization","Bearer synthetic-test-friday")]
    cases=[
        base+[("X-Agent-Name","intelx")],
        base+[("X-Agent-Name","friday")],
        base+[("Authorization","Bearer synthetic-test-intelx")],
        base+[("X-API-Key","synthetic-test-friday")],
        base+[("X-API-Key","")],
        [("X-Agent-Name","friday"),("X-API-Key","synthetic-test-friday"),("X-API-Key","synthetic-test-intelx")],
        [("X-Agent-Name","friday, intelx"),base[1]],
        base+[("X-Access-Purpose","one"),("X-Access-Purpose","two")],
        base+[("X-On-Behalf-Of",""),("X-On-Behalf-Of","friday")],
    ]
    with TestClient(app) as c:
        for headers in cases:
            r=c.get(URL,params={"q":"fixture"},headers=headers)
            assert r.status_code==401, r.text
            assert "synthetic-test" not in r.text
        assert calls==[]
        for headers in (base,[("X-Agent-Name","friday"),("X-API-Key","synthetic-test-friday")]):
            assert c.get(URL,params={"q":"fixture"},headers=headers).status_code==200
        assert len(calls)==2 and all(call[0]=="friday" for call in calls)


@pytest.mark.parametrize("status,detail,expected,reason",[
    (503,{"internal":"fixture-private"},503,"owner_lexical_store_unavailable"),
    (403,"fixture-private",503,"owner_lexical_store_unavailable"),
    (422,"fixture-private",503,"owner_lexical_store_unavailable"),
    (500,{"trace":"fixture-private"},503,"owner_lexical_store_unavailable"),
    (503,{"status":"unavailable","reason":"owner_lexical_candidate_limit"},503,"owner_lexical_candidate_limit"),
    (403,"Memory identity unavailable",403,None),
])
def test_owner_search_sanitizes_internal_http_failure(monkeypatch,caplog,status,detail,expected,reason):
    from fastapi import HTTPException
    from fastapi.testclient import TestClient
    app=_app(monkeypatch)
    def fail(*a):raise HTTPException(status,detail=detail)
    monkeypatch.setattr(lane,"_read",fail)
    caplog.set_level("INFO",logger=lane.logger.name)
    with TestClient(app) as c:
        r=c.get(URL,params={"q":"fixture"},headers=HEADERS)
        assert r.status_code==expected
        if reason:assert r.json()["detail"]["reason"]==reason
        assert "fixture-private" not in r.text
    assert "fixture-private" not in caplog.text
