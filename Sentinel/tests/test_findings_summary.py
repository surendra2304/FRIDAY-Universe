"""Count existing findings without assessment, private rows or writes."""
import asyncio
from types import SimpleNamespace as N

import httpx
from fastapi import FastAPI, HTTPException
from sqlalchemy.dialects import oracle as oracle_dialect

from sentinel.api import findings_summary as lane
from sentinel.core.models import Finding, FindingStatus, SeverityLevel
from sentinel.storage.repositories import oracle as oracle_repo
from sentinel.storage.repositories.in_memory import InMemoryFindingRepository
from sentinel.storage.repositories.oracle import OracleFindingRepository

KEY = "sentinel-synthetic-summary-key-12345678"
URL = "/api/v1/findings/summary"


def test_findings_summary_scoped_count_and_auth(monkeypatch):
    memory = InMemoryFindingRepository()
    durable = OracleFindingRepository()
    config = N(storage_backend_normalized="memory", api_key=N(get_secret_value=lambda: KEY))
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    monkeypatch.setattr(lane, "get_settings", lambda: config)
    monkeypatch.setattr(lane, "_pending", None)
    current = [memory]
    monkeypatch.setattr(lane, "get_finding_repository", lambda: current[0])
    app = FastAPI()
    app.include_router(lane.router, prefix="/api/v1")

    @app.get("/api/v1/findings/{finding_id}")
    async def detail(finding_id):
        raise HTTPException(404)

    calls = []

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            calls.append("closed")

        async def execute(self, stmt):
            compiled = stmt.compile(dialect=oracle_dialect.dialect())
            sql = str(compiled).upper()
            assert "SELECT COUNT(" in sql and "SENTINEL_FINDINGS" in sql and "STATUS" in sql
            assert list(compiled.params.values()) == ["open"]
            calls.append("select")
            return N(scalar_one=lambda: 2)

        async def commit(self):
            raise AssertionError("read must not commit")

        def add(self, *args):
            raise AssertionError("read must not write")

        async def flush(self):
            raise AssertionError("read must not write")

    monkeypatch.setattr(oracle_repo, "get_session_factory", lambda: Session)

    async def scenario():
        for idx, state in enumerate((FindingStatus.OPEN, FindingStatus.REMEDIATED, FindingStatus.OPEN)):
            await memory.save_finding(Finding(
                id=f"fixture-{idx}", task_id="fixture-task",
                title="Private synthetic finding", description="Private synthetic detail",
                target_ref="fixture", severity=SeverityLevel.LOW,
                status=state, evidence_refs=["fixture-evidence"],
            ))
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as c:
            h = {"X-API-Key": KEY}
            assert (await c.get(URL)).status_code == 401
            assert (await c.get(URL, headers={"X-API-Key": "wrong"})).status_code == 403
            for suffix in ("?status=remediated", "?status=open&task_id=fixture", "?status=open&status=open"):
                assert (await c.get(URL + suffix, headers=h)).status_code == 422
            r = await c.get(URL + "?status=open", headers=h)
            assert r.status_code == 200
            j = r.json()
            assert j["source"] == "memory" and j["count"] == 2 and j["assessment_run"] is False
            assert j["task_id"] is j["severity"] is None and "Private synthetic" not in r.text
            config.storage_backend_normalized = "oracle"
            assert (await c.get(URL, headers=h)).status_code == 503
            current[0] = durable
            r = await c.get(URL, headers=h)
            assert r.status_code == 200 and r.json()["source"] == "oracle" and r.json()["count"] == 2
            assert calls == ["select", "closed"]
            monkeypatch.setenv("SENTINEL_API_KEY", "short")
            assert (await c.get(URL, headers=h)).status_code == 503
            assert calls == ["select", "closed"]

    asyncio.run(scenario())


def test_findings_summary_deadline_retains_single_worker(monkeypatch):
    durable = OracleFindingRepository()
    config = N(storage_backend_normalized="oracle", api_key=N(get_secret_value=lambda: KEY))
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    monkeypatch.setattr(lane, "get_settings", lambda: config)
    monkeypatch.setattr(lane, "get_finding_repository", lambda: durable)
    monkeypatch.setattr(lane, "_READ_TIMEOUT_SECONDS", 0.01)
    monkeypatch.setattr(lane, "_pending", None)
    app = FastAPI()
    app.include_router(lane.router, prefix="/api/v1")

    async def scenario():
        release = asyncio.Event()
        calls = []
        cancelled = []

        async def held_count():
            calls.append("read")
            try:
                await release.wait()
            except asyncio.CancelledError:
                cancelled.append(True)
                raise
            return 2

        monkeypatch.setattr(durable, "count_open_findings", held_count)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as c:
            h = {"X-API-Key": KEY}
            assert (await c.get(URL, headers=h)).status_code == 503
            assert (await c.get(URL, headers=h)).status_code == 503
            assert calls == ["read"] and not cancelled
            release.set()
            for _ in range(50):
                if lane._pending is None:
                    break
                await asyncio.sleep(.001)
            r = await c.get(URL, headers=h)
            assert r.status_code == 200 and r.json()["count"] == 2
            assert calls == ["read", "read"] and not cancelled

    asyncio.run(scenario())
