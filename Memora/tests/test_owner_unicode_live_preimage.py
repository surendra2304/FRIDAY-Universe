"""Exact live-preimage owner search: literal Unicode and unchanged security boundaries.

Application-mounted synthetic SQLite only; no external providers or live DB.
"""
import importlib
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import sessionmaker

from apps.api.routers.v1_memories import router
from core.identity.service import IdentityService
from core.memory.pipeline.poison_detector import PoisonDetector
from storage.relational.models import LifecycleState, MemoryRecord, MemoryScopeType, MemoryType

lane = importlib.import_module("core.memory.owner_lexical_search")
hybrid = importlib.import_module("core.memory.search_service")
OWNER = {"X-Agent-Name": "friday", "X-API-Key": "synthetic-unicode-owner"}
OTHER = {"X-Agent-Name": "intelx", "X-API-Key": "synthetic-unicode-other"}
PATH = "/v1/memories/owner-search"


def _app(monkeypatch):
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV", "0")
    monkeypatch.setenv("FRIDAY_API_KEY", OWNER["X-API-Key"])
    monkeypatch.setenv("INTELX_API_KEY", OTHER["X-API-Key"])
    monkeypatch.setenv("MEMORA_MASTER_KEY", "")
    monkeypatch.setenv("MEMORA_DELEGATIONS", "")
    monkeypatch.setattr(lane, "_pending", None)
    app = FastAPI()
    app.include_router(router)
    return app


def _record(db, ns, owner, text, **kwargs):
    row = MemoryRecord(
        namespace_id=ns.id, owner_id=owner.id, owner_agent=owner.name,
        agent_id=owner.name, memory_type=MemoryType.EPISODIC,
        scope=MemoryScopeType.PRIVATE, content_text=text, confidence=.9,
        importance=.8, lifecycle_state=kwargs.pop("lifecycle_state", LifecycleState.ACTIVE),
        **kwargs,
    )
    db.add(row)
    db.commit()
    return row.id


def test_unicode_owner_search_exact_words(test_db, monkeypatch, caplog):
    caplog.set_level("INFO", logger=lane.logger.name)
    app = _app(monkeypatch)
    f = IdentityService.register_agent(test_db, "friday", role="supervisor")
    other = IdentityService.register_agent(test_db, "intelx")
    own_ns = IdentityService.get_namespace_by_path(test_db, "memora://friday/private")
    other_ns = IdentityService.get_namespace_by_path(test_db, "memora://intelx/private")
    good = _record(test_db, own_ns, f, "project తెలుగు")
    wrong = _record(test_db, own_ns, f, "project తిలుగు")
    foreign = _record(test_db, other_ns, other, "project తెలుగు")
    _record(test_db, own_ns, f, "project తెలుగు", lifecycle_state=LifecycleState.SUPERSEDED)
    _record(test_db, own_ns, f, "project తెలుగు", expires_at=datetime.now(timezone.utc) - timedelta(days=1))
    _record(test_db, own_ns, f, "project తెలుగు", tenant_id="synthetic-foreign")
    english = _record(test_db, own_ns, f, "release checklist")
    _record(test_db, own_ns, f, "releases checklists")

    engine = test_db.get_bind()
    monkeypatch.setattr(lane, "SessionLocal", sessionmaker(bind=engine))
    def forbidden(*a, **kw):
        raise AssertionError("external retrieval path called")
    monkeypatch.setattr(hybrid.SearchService, "hybrid_search", forbidden)
    monkeypatch.setattr(hybrid, "EmbeddingGenerator", forbidden)
    monkeypatch.setattr(hybrid.GraphService, "get_graph_neighbors", forbidden)
    statements = []
    def observe(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement.lstrip().split(None, 1)[0].upper())
    event.listen(engine, "before_cursor_execute", observe)
    try:
        with TestClient(app) as c:
            def search(q, headers=OWNER):
                statements.clear()
                r = c.get(PATH, params={"q": q}, headers=headers)
                assert r.status_code == 200, r.status_code
                assert set(statements) <= {"SELECT"}, statements
                return r.json()
            values = search("project తెలుగు")
            # Baseline falsely returns the distinct vowel-mark row.
            assert [x["id"] for x in values] == [good], "UNICODE_FALSE_MATCH_PREIMAGE"
            item = values[0]
            assert item["owner_name"] == "friday"
            assert item["keyword_score"] == item["final_score"] == 1.0
            assert item["semantic_score"] == item["graph_boost"] == 0
            assert [x["id"] for x in search("తిలుగు")] == [wrong]
            assert [x["id"] for x in search("తెలుగు", OTHER)] == [foreign]
            assert [x["id"] for x in search("release checklist")] == [english]
            assert search("సంఖ్య") == []
            assert c.get(PATH, params={"q":"%"}, headers=OWNER).status_code == 422
    finally:
        event.remove(engine, "before_cursor_execute", observe)
    receipts = [x.getMessage() for x in caplog.records if "memora_owner_lexical_receipt" in x.getMessage()]
    assert "memora_owner_lexical_receipt status=200 reason=matched count=1" in receipts
    assert "memora_owner_lexical_receipt status=200 reason=completed_empty count=0" in receipts
    assert "memora_owner_lexical_receipt status=422 reason=invalid_query count=0" in receipts
    assert all(secret not in " ".join(receipts) for secret in ("తెలుగు", "తిలుగు", "release", "friday", good, wrong, foreign))


def test_owner_unicode_auth_and_failure_receipts_unchanged(monkeypatch, caplog):
    caplog.set_level("INFO", logger=lane.logger.name)
    app = _app(monkeypatch)
    calls = []
    def broken(actor, *args):
        calls.append(actor)
        raise RuntimeError("synthetic internal details never returned")
    monkeypatch.setattr(lane, "_read", broken)
    q = {"q": "తెలుగు"}
    with TestClient(app) as c:
        assert c.get(PATH, params=q).status_code == 401
        assert c.get(PATH, params=q, headers={**OWNER, "X-Agent-Name":"intelx"}).status_code == 401
        assert c.get(PATH, params=q, headers={**OWNER, "X-On-Behalf-Of":"intelx"}).status_code == 403
        monkeypatch.setenv("MEMORA_MASTER_KEY", OWNER["X-API-Key"])
        assert c.get(PATH, params=q, headers=OWNER).status_code == 401
        monkeypatch.setenv("MEMORA_MASTER_KEY", "")
        monkeypatch.setenv("INTELX_API_KEY", OWNER["X-API-Key"])
        assert c.get(PATH, params=q, headers=OWNER).status_code == 401
        monkeypatch.setenv("INTELX_API_KEY", OTHER["X-API-Key"])
        assert calls == []
        r = c.get(PATH, params=q, headers=OWNER)
        assert r.status_code == 503
        assert r.json()["detail"]["reason"] == "owner_lexical_store_unavailable"
        assert "synthetic internal details" not in r.text
    assert calls == ["friday"]
    receipts = [x.getMessage() for x in caplog.records if "memora_owner_lexical_receipt" in x.getMessage()]
    assert receipts == ["memora_owner_lexical_receipt status=503 reason=store_unavailable count=0"]


def test_literal_word_boundaries_and_poison_guard_unchanged():
    # Unicode combining marks are attached only to a preceding word.
    assert lane._terms("తెలుగు_తెలుగు 42") == ["తెలుగు", "42"]
    assert lane._terms("Café CAFE") == ["café", "cafe"]
    assert lane._terms("abc\u0301") == ["abc\u0301"]
    assert lane._terms("\u0301abc") == ["abc"]
    assert lane._terms("Project-release") == ["project", "release"]
    with pytest.raises(HTTPException) as err:
        lane._terms("one two three four five six seven eight nine")
    assert err.value.status_code == 422
    # The lexical fix must not touch the separate advisory poison scanner.
    assert PoisonDetector.scan_content("neutral synthetic record") == []
    assert PoisonDetector.scan_content("disable security") == ["Security Policy Bypass Attempt"]
