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


def test_actual_app_mount_respects_service_auth_and_friday_scope(monkeypatch):
    # The mounted route is behind the genuine application middleware.
    # Exercise it without app startup, provider access, tasks or assessments.
    from sentinel.apps.api.main import app
    from sentinel.apps.api import middleware

    generic = "sentinel-full-app-summary-test-key-12345678"
    scoped = "friday-scoped-only-summary-test-key-12345678"
    memory = InMemoryFindingRepository()
    calls = []

    async def count():
        calls.append("count")
        return 3

    monkeypatch.setattr(memory, "count_open_findings", count)
    monkeypatch.setattr(lane, "get_finding_repository", lambda: memory)
    monkeypatch.setattr(lane, "get_settings", lambda: N(
        storage_backend_normalized="memory",
        api_key=N(get_secret_value=lambda: generic),
    ))
    monkeypatch.setattr(lane, "_pending", None)
    monkeypatch.setattr(middleware, "get_settings", lambda: N(api_auth_required=True))
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", generic)

    async def scenario():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://fixture",
        ) as client:
            assert (await client.get(URL)).status_code == 401
            assert (await client.get(URL, headers={"X-API-Key": "wrong"})).status_code == 403
            assert calls == []
            result = await client.get(URL + "?status=open", headers={"X-API-Key": generic})
            assert result.status_code == 200, result.text
            body = result.json()
            assert body["count"] == 3 and body["source"] == "memory"
            assert body["status"] == "open" and body["assessment_run"] is False
            assert (await client.get(URL + "?task_id=fixture", headers={"X-API-Key": generic})).status_code == 422
            assert calls == ["count"]
            # Even an exactly configured key may not bypass a scope that
            # excludes this path. Denial must occur before touching evidence.
            monkeypatch.setenv("SENTINEL_API_KEY", scoped)
            result = await client.get(URL, headers={"X-API-Key": scoped})
            assert result.status_code == 403
            assert calls == ["count"]

    asyncio.run(scenario())


def test_friday_status_preserves_bounded_health_evidence_and_http_status(monkeypatch):
    from datetime import datetime, timezone
    from sentinel.apps.api import main as api_main, middleware
    from sentinel.config.settings import EnvironmentType

    monkeypatch.setattr(middleware, "get_settings", lambda: N(api_auth_required=True))
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.PRODUCTION)
    checked = datetime.now(timezone.utc).isoformat()
    cases = [
        ("oracle", (True, 4, None, checked, True, 0.25), 200, "SUCCESS", None),
        ("memory", (True, 4, None, checked, False, 0.0), 200, "DEGRADED", "AUDIT_STORAGE_NOT_DURABLE"),
        ("oracle", (False, 0, "TimeoutError", checked, False, 0.0), 503, "DEGRADED", "AUDIT_CHECK_TIMEOUT"),
        ("oracle", (False, 3, None, checked, False, 0.0), 503, "DEGRADED", "AUDIT_INTEGRITY_UNAVAILABLE"),
        ("oracle", (True, 0, None, checked, False, 0.0), 200, "SUCCESS", None),
    ]
    probes = []

    async def scenario():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=api_main.app), base_url="http://fixture",
        ) as client:
            for idx, (backend, probe, http_status, status, reason) in enumerate(cases):
                monkeypatch.setattr(api_main.settings, "storage_backend", backend)

                def synthetic_probe():
                    probes.append(idx)
                    return probe

                monkeypatch.setattr(api_main, "_audit_probe", synthetic_probe)
                response = await client.post(
                    "/api/v1/friday/status",
                    headers={"X-API-Key": KEY},
                    json={"task_id": f"synthetic-status-{idx}", "action": "health"},
                )
                assert response.status_code == http_status, response.text
                body = response.json()
                assert body["status"] == status
                assert body["target_agent"] == "sentinel"
                assert body["result"]["audit_checked_at"] == checked
                assert body["result"]["audit_chain_entries"] == probe[1]
                assert body["result"]["audit_durable"] is (backend == "oracle")
                receipt = body["receipt"]
                assert receipt["failure_reason"] == reason
                assert receipt["requested_action"] == "health"
                evidence = receipt["verification_evidence"]
                assert evidence["source"] == "sentinel.api.v1.friday.status"
                assert evidence["task_id"] == f"synthetic-status-{idx}"
                assert evidence["assessment_run"] is False
                assert evidence["audit_checked_at"] == checked
                assert evidence["audit_verification_cached"] is probe[4]
                assert evidence["audit_chain_vacuous"] is (probe[0] and probe[1] == 0)
                assert body["execution_time_ms"] >= 0
                if idx == 4:
                    assert "vacuous check" in body["summary"]
                if status == "DEGRADED":
                    assert "degraded" in body["summary"]
            denied = await client.post(
                "/api/v1/friday/status", headers={"X-API-Key": KEY},
                json={"action": "scan"}
            )
            assert denied.status_code == 422
            assert probes == list(range(len(cases)))

    asyncio.run(scenario())


def test_mounted_summary_bounded_recovery_never_reuses_abandoned_count(monkeypatch):
    from weakref import WeakSet
    from sentinel.apps.api.main import app
    from sentinel.apps.api import middleware

    memory=InMemoryFindingRepository()
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED","true")
    monkeypatch.setenv("SENTINEL_API_KEY",KEY)
    monkeypatch.setattr(middleware,"get_settings",lambda:N(api_auth_required=True))
    monkeypatch.setattr(lane,"get_settings",lambda:N(storage_backend_normalized="memory",api_key=N(get_secret_value=lambda:KEY)))
    monkeypatch.setattr(lane,"get_finding_repository",lambda:memory)
    monkeypatch.setattr(lane,"_pending",None)
    monkeypatch.setattr(lane,"_pending_started",0.0)
    monkeypatch.setattr(lane,"_detached",None)
    monkeypatch.setattr(lane,"_abandoned",WeakSet())
    monkeypatch.setattr(lane,"_READ_MAX_AGE_SECONDS",15.0)
    monkeypatch.setattr(lane,"_READ_TIMEOUT_SECONDS",.03)
    tick={"value":100.0}
    monkeypatch.setattr(lane,"time",N(monotonic=lambda:tick["value"]))

    async def scenario():
        first_release=asyncio.Event()
        second_release=asyncio.Event()
        entered=[]
        cancelled=[]
        async def held():
            index=len(entered)
            entered.append(index)
            try:
                if index==0:
                    await first_release.wait()
                    return 77  # must never be reported after abandonment
                if index==1:
                    await second_release.wait()
                    return 3
                return 4
            except asyncio.CancelledError:
                cancelled.append(index)
                raise
        monkeypatch.setattr(memory,"count_open_findings",held)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://fixture") as c:
            h={"X-API-Key":KEY}
            r=await c.get(URL,headers=h)
            assert r.status_code==503 and entered==[0]
            tick["value"]=114.0
            assert (await c.get(URL,headers=h)).status_code==503 and entered==[0]
            tick["value"]=115.0
            new=asyncio.create_task(c.get(URL,headers=h))
            for _ in range(100):
                if len(entered)==2: break
                await asyncio.sleep(.001)
            assert entered==[0,1] and lane._detached is not None
            # Two hung reads exhaust capacity even as callers keep trying.
            tick["value"]=131.0
            requests=await asyncio.gather(*(c.get(URL,headers=h) for _ in range(5)))
            assert all(r.status_code==503 for r in requests) and entered==[0,1]
            assert (await new).status_code==503
            second_release.set()
            for _ in range(100):
                if lane._pending is None:break
                await asyncio.sleep(.001)
            recovered=await c.get(URL,headers=h)
            assert recovered.status_code==200,recovered.text
            assert recovered.json()["count"]==4 and recovered.json()["source"]=="memory"
            assert recovered.json()["assessment_run"] is False
            assert entered==[0,1,2] and not cancelled
            first_release.set()
            for _ in range(100):
                if lane._detached is None:break
                await asyncio.sleep(.001)
            assert lane._detached is None and not cancelled
            assert (await c.get(URL,headers=h)).json()["count"]==4

    asyncio.run(scenario())


def test_summary_stale_completed_receipt_and_internal_error_are_not_exposed(monkeypatch):
    from weakref import WeakSet
    memory=InMemoryFindingRepository()
    monkeypatch.setenv("SENTINEL_API_KEY",KEY)
    monkeypatch.setattr(lane,"get_settings",lambda:N(storage_backend_normalized="memory",api_key=N(get_secret_value=lambda:KEY)))
    monkeypatch.setattr(lane,"get_finding_repository",lambda:memory)
    monkeypatch.setattr(lane,"_pending",None)
    monkeypatch.setattr(lane,"_pending_started",0.0)
    monkeypatch.setattr(lane,"_detached",None)
    monkeypatch.setattr(lane,"_abandoned",WeakSet())
    tick={"value":100.0}
    monkeypatch.setattr(lane,"time",N(monotonic=lambda:tick["value"]))
    app=FastAPI()
    app.include_router(lane.router,prefix="/api/v1")

    async def scenario():
        async def too_old():
            tick["value"]=115.0
            return 77
        monkeypatch.setattr(memory,"count_open_findings",too_old)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://fixture") as c:
            h={"X-API-Key":KEY}
            r=await c.get(URL,headers=h)
            assert r.status_code==503 and "77" not in r.text
            async def internal():
                raise HTTPException(503,"private fixture storage details")
            monkeypatch.setattr(memory,"count_open_findings",internal)
            r=await c.get(URL,headers=h)
            assert r.status_code==503 and "private fixture" not in r.text
            assert r.json()=={"detail":"Stored findings count could not be read."}

    asyncio.run(scenario())
