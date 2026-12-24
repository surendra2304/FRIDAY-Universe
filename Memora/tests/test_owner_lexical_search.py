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
    _record(test_db, ns, f, "Tampered deployment runbook.", provenance={"hmac_signature":"bogus"})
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


def test_enhancement_routes_scope_scores_to_named_agents_and_discard_content(monkeypatch):
    from fastapi.testclient import TestClient
    from apps.api.routers import enhanced_memory as enhanced
    from apps.api.dependencies import AGENT_API_KEY_ENV_VARS

    for env_var in AGENT_API_KEY_ENV_VARS.values():
        monkeypatch.setenv(env_var, "")
    monkeypatch.setenv("FRIDAY_API_KEY", "synthetic-enhancement-friday")
    monkeypatch.setenv("INTELX_API_KEY", "synthetic-enhancement-intelx")
    monkeypatch.setenv("MEMORA_MASTER_KEY", "synthetic-master")
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV", "1")
    monkeypatch.setenv("MEMORA_DELEGATIONS", "friday>intelx:read")
    monkeypatch.setattr(enhanced, "_actor_enhancers", {})
    app = FastAPI()
    app.include_router(enhanced.router)
    prefix = "/v1/memories/enhance"
    friday = {"X-Agent-Name":"friday","X-API-Key":"synthetic-enhancement-friday"}
    intelx = {"X-Agent-Name":"intelx","X-API-Key":"synthetic-enhancement-intelx"}
    payload = {"memory_id":"shared-id","content":"synthetic PRIVATE CONTENT A",
               "namespace":"synthetic PRIVATE NAMESPACE A","scope":"private"}

    with TestClient(app) as client:
        for method, path, params in [
            ("POST", "/score", payload), ("POST", "/consolidate", {}),
            ("GET", "/ranking", {}), ("GET", "/provenance/shared-id", {}),
            ("POST", "/record-access/shared-id", {}), ("GET", "/stats", {}),
            ("POST", "/predict-importance", {"content":"synthetic","scope":"private"}),
        ]:
            assert client.request(method, prefix + path, json=params if method == "POST" else None).status_code == 401
        assert client.get(prefix + "/stats", headers={**friday,"X-Agent-Name":"intelx"}).status_code == 401
        assert client.get(prefix + "/stats", headers={**friday,"X-API-Key":"synthetic-master"}).status_code == 401
        assert client.get(prefix + "/stats", headers={**friday,"X-On-Behalf-Of":"intelx"}).status_code == 403
        assert enhanced._actor_enhancers == {}

        r = client.post(prefix + "/score", json=payload, headers=friday)
        assert r.status_code == 200, r.text
        assert r.json()["basis"] == enhanced.SCORE_BASIS
        score = r.json()["score_details"]
        assert score["frequency"] == 0
        assert score["recency"] == pytest.approx(.15)
        assert score["scope"] == pytest.approx(.1)
        assert score["length"] == pytest.approx(len(payload["content"]) / 1000 * .1)
        assert r.json()["importance"] == pytest.approx(sum(score.values()))
        assert enhanced._actor_enhancers["friday"].memory_scores["shared-id"].last_accessed == 0
        r = client.get(prefix + "/ranking", headers=friday)
        assert [m["memory_id"] for m in r.json()["ranking"]] == ["shared-id"]
        assert client.get(prefix + "/ranking", headers=intelx).json()["ranking"] == []
        assert client.get(prefix + "/provenance/shared-id", headers=intelx).status_code == 404
        assert client.post(prefix + "/record-access/shared-id", headers=intelx).status_code == 404
        assert client.get(prefix + "/stats", headers=intelx).json()["total_accesses"] == 0
        assert client.post(prefix + "/score", json={**payload,"content":"synthetic B"}, headers=intelx).status_code == 200

        assert client.post(prefix + "/record-access/shared-id", headers=friday).status_code == 200
        rescored = client.post(prefix + "/score", json=payload, headers=friday).json()
        assert rescored["score_details"]["frequency"] == pytest.approx(.04)
        assert rescored["score_details"]["recency"] == pytest.approx(.3, abs=1e-5)
        assert rescored["importance"] == pytest.approx(sum(rescored["score_details"].values()))
        assert client.get(prefix + "/stats", headers=friday).json()["total_accesses"] == 1
        assert client.get(prefix + "/stats", headers=intelx).json()["total_accesses"] == 0
        for headers in (friday, intelx):
            response = client.get(prefix + "/stats", headers=headers)
            assert response.status_code == 200
            for score in response.json()["most_accessed"]:
                assert set(score) == {"memory_id","importance","access_count"}
            assert "PRIVATE CONTENT" not in response.text
            assert "PRIVATE NAMESPACE" not in response.text
            provenance = client.get(prefix + "/provenance/shared-id", headers=headers).json()
            assert provenance["provenance"] == []
            assert provenance["stored_provenance_verified"] is False
        assert client.post(prefix + "/consolidate", headers=friday).status_code == 501
        assert client.get(prefix + "/ranking", params={"limit":101}, headers=friday).status_code == 422
        assert client.get(prefix + "/ranking", params={"limit":-1}, headers=friday).status_code == 422
    assert set(enhanced._actor_enhancers) == {"friday","intelx"}
    for enhancer in enhanced._actor_enhancers.values():
        for score in enhancer.memory_scores.values():
            assert score.content == score.namespace == score.scope == ""


def test_enhancement_route_cache_is_bounded(monkeypatch):
    from fastapi.testclient import TestClient
    from apps.api.routers import enhanced_memory as enhanced
    from apps.api.dependencies import AGENT_API_KEY_ENV_VARS

    for env_var in AGENT_API_KEY_ENV_VARS.values():
        monkeypatch.setenv(env_var, "")
    monkeypatch.setenv("FRIDAY_API_KEY", "synthetic-cache-friday")
    monkeypatch.setenv("MEMORA_MASTER_KEY", "")
    monkeypatch.setattr(enhanced, "_actor_enhancers", {})
    monkeypatch.setattr(enhanced, "MAX_SCORES_PER_AGENT", 2)
    monkeypatch.setattr(enhanced, "MAX_RECENT_ACCESSES", 2)
    app = FastAPI()
    app.include_router(enhanced.router)
    headers = {"X-Agent-Name":"friday","X-API-Key":"synthetic-cache-friday"}
    prefix = "/v1/memories/enhance"
    with TestClient(app) as client:
        for memory_id in ("one","two","three"):
            response = client.post(prefix + "/score", json={
                "memory_id":memory_id,"content":"dummy","namespace":"dummy","scope":"private"
            }, headers=headers)
            assert response.status_code == 200, response.text
        assert client.get(prefix + "/provenance/one", headers=headers).status_code == 404
        for _ in range(3):
            assert client.post(prefix + "/record-access/two", headers=headers).status_code == 200
        stats = client.get(prefix + "/stats", headers=headers).json()
        assert stats["total_accesses"] == 3
        assert stats["recent_accesses"] == 2
        assert stats["most_accessed"][0]["memory_id"] == "two"
    assert len(enhanced._actor_enhancers["friday"].memory_scores) == 2
    assert len(enhanced._actor_enhancers["friday"].access_log) == 2


def test_enhancement_private_inputs_require_json_and_do_not_echo_invalid_values(monkeypatch):
    from fastapi.testclient import TestClient
    from apps.api.routers import enhanced_memory as enhanced
    from apps.api.dependencies import AGENT_API_KEY_ENV_VARS

    for env_var in AGENT_API_KEY_ENV_VARS.values():
        monkeypatch.setenv(env_var, "")
    monkeypatch.setenv("FRIDAY_API_KEY", "synthetic-private-friday")
    monkeypatch.setenv("MEMORA_MASTER_KEY", "")
    monkeypatch.setattr(enhanced, "_actor_enhancers", {})
    app = FastAPI()
    app.include_router(enhanced.router)
    headers = {"X-Agent-Name":"friday","X-API-Key":"synthetic-private-friday"}
    prefix = "/v1/memories/enhance"
    secret = "PRIVATE_SYNTHETIC_SENTINEL"
    score_payload = {"memory_id":"score","content":secret,"namespace":secret,"scope":"private"}
    prediction_payload = {"content":secret,"scope":"private","predicted_accesses":0}
    with TestClient(app) as client:
        for path, payload in [("/score", score_payload), ("/predict-importance", prediction_payload)]:
            for body in (None, payload):
                response = client.post(prefix + path, headers=headers, params=payload, json=body)
                assert response.status_code == 422
                assert response.json()["detail"] == "Use a JSON body, not URL query parameters"
                assert secret not in response.text
            response = client.post(prefix + path, headers=headers, json={**payload, "content":[secret]})
            assert response.status_code == 422
            assert response.json()["detail"] == "Invalid enhancement request"
            assert secret not in response.text
        assert enhanced._actor_enhancers == {}
        response = client.post(prefix + "/predict-importance", headers=headers, json=prediction_payload)
        assert response.status_code == 200, response.text
        assert secret not in response.text
        assert response.json()["content_length"] == len(secret)
        assert enhanced._actor_enhancers["friday"].memory_scores == {}
