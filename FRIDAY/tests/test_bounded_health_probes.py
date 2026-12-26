"""Actual ASGI health/ready paths with synthetic blocked Oracle checkout."""
import asyncio
import threading

import pytest
from httpx import ASGITransport, AsyncClient
from friday.api import server
from friday.core import oracle
from friday_deep.health import Check, Health, Report


@pytest.fixture
def isolated_health(monkeypatch):
    monkeypatch.setattr(server, "_HEALTH_PROBE_WORKERS", {})
    monkeypatch.setattr(server, "_HEALTH_PROBE_TIMEOUT_SECONDS", 0.3)
    monkeypatch.setattr(server, "build_health_report", lambda _: Report(
        Health.HEALTHY, [Check("friday", Health.HEALTHY, "synthetic fixture")]))
    monkeypatch.setattr(server, "_probe_disk", lambda: (1024.0, "healthy", False))
    monkeypatch.setattr(server, "_peers_mesh_state", lambda: "configured_unverified")
    monkeypatch.setattr(server, "validate_runtime_environment",
                        lambda **_: {"valid": True, "issues": []})
    actual_settings = server.get_settings()
    fixture_settings = actual_settings.model_copy(update={
        "memory_backend": "oracle", "database_url": "oracle+oracledb://synthetic:fixture@invalid.example:1522/?service_name=TEST",
    })
    monkeypatch.setattr(server, "get_settings", lambda: fixture_settings)

    entered=threading.Event()
    release=threading.Event()
    attempts=[]
    statements=[]
    closes=[]
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            closes.append(True)
        def execute(self, statement):
            statements.append(str(statement))
    class Engine:
        def connect(self):
            attempts.append(threading.get_ident())
            entered.set()
            if not release.wait(5):
                raise TimeoutError("fixture checkout was not released")
            return Connection()
    def engine_for_health(_dsn, *, create_schema):
        assert create_schema is False  # health is a read-only connection probe
        return Engine()
    monkeypatch.setattr(oracle, "get_engine", engine_for_health)
    try:
        yield entered, release, attempts, statements, closes
    finally:
        release.set()
        for future in server._HEALTH_PROBE_WORKERS.values():
            future.result(timeout=5)


async def wait_entered(entered):
    for _ in range(100):
        if entered.is_set():
            return
        await asyncio.sleep(0.01)
    pytest.fail("synthetic checkout was not entered")


async def wait_worker_finished():
    for _ in range(100):
        future=server._HEALTH_PROBE_WORKERS.get("database")
        if future is not None and future.done():
            return
        await asyncio.sleep(0.01)
    pytest.fail("synthetic worker did not recover")


@pytest.mark.asyncio
async def test_cold_checkout_does_not_block_openapi_or_fan_out(isolated_health):
    entered, release, attempts, statements, closes=isolated_health
    async with AsyncClient(transport=ASGITransport(app=server.app),base_url="http://testserver") as client:
        pending=asyncio.create_task(client.get("/health"))
        await wait_entered(entered)
        burst=[asyncio.create_task(client.get(path)) for path in ["/ready","/api/health","/api/ready","/ready"]]
        live=await asyncio.wait_for(client.get("/openapi.json"),timeout=2)
        assert live.status_code==200 and not release.is_set()
        health,*others=await asyncio.wait_for(asyncio.gather(pending,*burst),timeout=3)
        assert health.status_code==503
        assert health.json()["status"]=="degraded"
        assert health.json()["dependencies"]["database"]["detail"]=="DATABASE_PROBE_TIMEOUT"
        assert health.json()["capabilities"]["memory_backend"]["state"]=="unavailable"
        assert all(r.status_code==503 for r in others)
        ready=others[0].json()
        assert ready["ready"] is False and ready["database"]=="unavailable"
        assert ready["database_error"]=="HealthProbeTimeout"
        # More polls while the original driver owns the checkout: no new work queued.
        again=await client.get("/ready")
        assert again.status_code==503 and len(attempts)==1 and not statements
        assert attempts[0]!=threading.get_ident()
        release.set()
        await wait_worker_finished()
        succeeded=await client.get("/health")
        assert succeeded.status_code==200 and succeeded.json()["status"]=="ok"
        recovered=await client.get("/ready")
        assert recovered.status_code==200 and recovered.json()["database_backend"]=="oracle"
        assert len(attempts)==3
        assert statements==["SELECT 1 FROM DUAL"]*3 and len(closes)==3


@pytest.mark.asyncio
async def test_cancelled_http_caller_does_not_cancel_checkout_or_duplicate(isolated_health):
    entered, release, attempts, statements, closes=isolated_health
    async with AsyncClient(transport=ASGITransport(app=server.app),base_url="http://testserver") as client:
        first=asyncio.create_task(client.get("/ready"))
        await wait_entered(entered)
        first.cancel()
        with pytest.raises(asyncio.CancelledError):
            await first
        another=await client.get("/health")
        assert another.status_code==503 and len(attempts)==1
        assert not server._HEALTH_PROBE_WORKERS["database"].cancelled()
        release.set()
        await wait_worker_finished()
        result=await client.get("/ready")
        assert result.status_code==200 and len(attempts)==2 and len(closes)==2


@pytest.mark.asyncio
async def test_other_blocking_probes_fail_closed_and_recover(isolated_health, monkeypatch):
    _, release, _, _, _=isolated_health
    release.set()
    disk_release=threading.Event()
    entered=threading.Event()
    calls=[]
    def disk():
        calls.append(True); entered.set()
        if not disk_release.wait(5):
            raise TimeoutError("fixture disk not released")
        return (1024.0,"healthy",False)
    monkeypatch.setattr(server,"_probe_disk",disk)
    try:
        async with AsyncClient(transport=ASGITransport(app=server.app),base_url="http://testserver") as client:
            pending=asyncio.create_task(client.get("/health"))
            await wait_entered(entered)
            ready=asyncio.create_task(client.get("/ready"))
            h,r=await asyncio.gather(pending,ready)
            assert h.status_code==503 and h.json()["dependencies"]["disk"]["detail"]=="DISK_PROBE_TIMEOUT"
            assert r.status_code==503 and r.json()["disk"]=="unknown: HealthProbeTimeout"
            assert len(calls)==1
            disk_release.set()
            for _ in range(100):
                if server._HEALTH_PROBE_WORKERS["disk"].done():
                    break
                await asyncio.sleep(.01)
            assert (await client.get("/ready")).status_code==200
            assert len(calls)==2
    finally:
        disk_release.set()
