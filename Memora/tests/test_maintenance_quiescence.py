"""Actual mounted maintenance receipt with synthetic ASGI and worker activity."""
import asyncio
import importlib
import threading
from types import SimpleNamespace

import pytest
from fastapi.responses import StreamingResponse
from httpx import ASGITransport, AsyncClient

from apps.api import main, maintenance
from core.maintenance_activity import MaintenanceActivity
horizon_sweeper=importlib.import_module('storage.convergence.horizon_sweeper')
tombstone_worker=importlib.import_module('storage.convergence.tombstone_worker')

PATH=maintenance.PATH
FRIDAY={"X-Agent-Name":"friday","X-API-Key":"synthetic-friday-maintenance-key"}
MEMORA={"X-Agent-Name":"memora","X-API-Key":"synthetic-memora-maintenance-key"}


@pytest.fixture
def isolated_receipt(monkeypatch):
    tracker=MaintenanceActivity()
    tracker.set_lifecycle("running")
    for name in ("consolidation","tombstone","horizon","shutdown_wiki"):
        tracker.configure_background(name,True)
    monkeypatch.setattr(main,"maintenance_activity",tracker)
    monkeypatch.setattr(maintenance,"maintenance_activity",tracker)
    monkeypatch.setattr(tombstone_worker,"maintenance_activity",tracker)
    monkeypatch.setattr(horizon_sweeper,"maintenance_activity",tracker)
    monkeypatch.setenv("FRIDAY_API_KEY",FRIDAY["X-API-Key"])
    monkeypatch.setenv("MEMORA_API_KEY",MEMORA["X-API-Key"])
    monkeypatch.setenv("SENTINEL_API_KEY","synthetic-sentinel-key")
    monkeypatch.setenv("MEMORA_MASTER_KEY","synthetic-master-key")
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV","1")
    original_routes=list(main.app.router.routes)
    try:
        yield tracker
    finally:
        main.app.router.routes[:]=original_routes


def client():
    # The actual ASGI GET assertions below prove route mounting. New FastAPI
    # versions represent included routers lazily without a .path attribute.
    assert any(m.cls is maintenance.MaintenanceActivityMiddleware for m in main.app.user_middleware)
    return AsyncClient(transport=ASGITransport(app=main.app),base_url="http://testserver")


@pytest.mark.asyncio
async def test_strict_auth_and_zero_snapshot_is_not_safe(isolated_receipt):
    async with client() as c:
        for headers,status in [
            ({},401),
            ({"X-Agent-Name":"friday"},401),
            ({"X-Agent-Name":"friday","X-API-Key":"synthetic-master-key"},401),
            ({"X-Agent-Name":"sentinel","X-API-Key":"synthetic-sentinel-key"},403),
            ({**FRIDAY,"X-On-Behalf-Of":"memora"},403),
        ]:
            response=await c.get(PATH,headers=headers)
            assert response.status_code==status
            assert "tracked_active_total" not in response.text
        for headers in [FRIDAY,MEMORA]:
            response=await c.get(PATH,headers=headers)
            assert response.status_code==200
            assert "no-store" in response.headers["cache-control"]
            data=response.json()
            assert data["tracked_active_total"]==0
            assert data["status"]=="unknown" and data["quiescent"] is None
            assert data["safe_to_restart"] is False
            assert data["scope"]=="single_process_observation"
            assert "synthetic" not in response.text


@pytest.mark.asyncio
async def test_actual_asgi_reads_writes_streaming_and_cancellation(isolated_receipt):
    read_entered=asyncio.Event()
    write_entered=asyncio.Event()
    release=asyncio.Event()
    async def read_handler():
        async def generate():
            read_entered.set()
            yield "fixture-stream"
            await release.wait()
            yield "done"
        return StreamingResponse(generate())
    async def write_handler():
        write_entered.set()
        await release.wait()
        return {"ok":True}
    main.app.add_api_route("/__maintenance_fixture_read__",read_handler,methods=["GET"])
    main.app.add_api_route("/__maintenance_fixture_write__",write_handler,methods=["POST"])
    async with client() as c:
        read=asyncio.create_task(c.get("/__maintenance_fixture_read__"))
        write=asyncio.create_task(c.post("/__maintenance_fixture_write__",json={"private":"never in receipt"}))
        try:
            await asyncio.wait_for(read_entered.wait(),1)
            await asyncio.wait_for(write_entered.wait(),1)
            result=await c.get(PATH,headers=FRIDAY)
            body=result.json()
            assert body["status"]=="busy" and body["quiescent"] is False
            assert body["active_http"]=={"read":1,"write_capable":1,"websocket":0}
            assert body["tracked_active_total"]==2 and "never in receipt" not in result.text
            write.cancel()
            with pytest.raises(asyncio.CancelledError):
                await write
            result=(await c.get(PATH,headers=FRIDAY)).json()
            assert result["active_http"]["write_capable"]==0
            assert result["active_http"]["read"]==1
            assert result["cancelled_http_observed"]==1
        finally:
            release.set()
            await read
        after=(await c.get(PATH,headers=FRIDAY)).json()
        assert after["tracked_active_total"]==0 and after["quiescent"] is None
        assert after["cancelled_http_observed"]==1 and not after["safe_to_restart"]


async def wait_entered(event):
    for _ in range(200):
        if event.is_set():
            return
        await asyncio.sleep(.01)
    pytest.fail("fixture background work did not start")


@pytest.mark.asyncio
async def test_actual_consolidation_background_marker(isolated_receipt,monkeypatch):
    from apps.api.routers import context_db
    entered=threading.Event()
    release=threading.Event()
    def compile_wiki(*,persist):
        assert persist is True
        entered.set()
        assert release.wait(4)
    monkeypatch.setattr(context_db,"get_service",lambda:SimpleNamespace(
        compile_wiki=compile_wiki,consolidate=lambda:None))
    monkeypatch.setattr(main,"_trim_glibc_heap",lambda:False)
    monkeypatch.setenv("MEMORA_SKILL_LEARNING_BG","0")
    task=asyncio.create_task(asyncio.to_thread(main._run_memora_bg_pass))
    try:
        await wait_entered(entered)
        async with client() as c:
            body=(await c.get(PATH,headers=FRIDAY)).json()
            assert body["status"]=="busy"
            assert body["background_workers"]["consolidation"]["state"]=="active"
            assert body["tracked_active_total"]==1
    finally:
        release.set()
        await task
    async with client() as c:
        body=(await c.get(PATH,headers=FRIDAY)).json()
        assert body["tracked_active_total"]==0
        assert body["status"]=="unknown"
        assert body["background_workers"]["consolidation"]["state"]=="configured_no_active_pass_observed"


@pytest.mark.asyncio
@pytest.mark.parametrize("name,module,worker_cls,pass_method",[
    ("tombstone",tombstone_worker,tombstone_worker.TombstoneConvergenceWorker,"run_convergence_pass"),
    ("horizon",horizon_sweeper,horizon_sweeper.HorizonSweeperWorker,"run_sweep_pass"),
])
async def test_actual_convergence_workers_are_tracked(isolated_receipt,monkeypatch,name,module,worker_cls,pass_method):
    worker=worker_cls()
    entered=threading.Event()
    release=threading.Event()
    def fake_pass(_db):
        entered.set()
        assert release.wait(4)
    monkeypatch.setattr(module,"SessionLocal",lambda:SimpleNamespace(close=lambda:None))
    monkeypatch.setattr(worker,pass_method,fake_pass)
    task=asyncio.create_task(asyncio.to_thread(worker._worker_loop,1))
    try:
        await wait_entered(entered)
        async with client() as c:
            data=(await c.get(PATH,headers=FRIDAY)).json()
            assert data["background_workers"][name]["active"]==1
            assert data["status"]=="busy"
    finally:
        worker._stop_event.set()
        release.set()
        await task
    async with client() as c:
        data=(await c.get(PATH,headers=FRIDAY)).json()
        assert data["background_workers"][name]["active"]==0
        assert data["status"]=="unknown" and not data["safe_to_restart"]
