"""Combined review only: actual Starlette route through gate and metrics.

Local snapshot is not an authenticated operator channel; don't mount in prod.
"""
import asyncio
import pytest
from starlette.applications import Starlette
from starlette.background import BackgroundTask
from starlette.responses import StreamingResponse
from starlette.routing import Route

from app.middleware.drain_admission import DrainAdmissionGate
from app.middleware import request_metrics
from app.observability import prometheus
from app.utils.memory_guard import MemoryGuard



def _set(gate, closed):
    """Internal test helper: each request binds a freshly observed view."""
    before = gate.snapshot()
    transition = gate.compare_and_set_admission(
        expected_instance=before.process_instance,
        expected_generation=before.generation,
        closed=closed,
    )
    assert transition.reason in ("applied", "unchanged")
    return transition.snapshot


def scope():
    return {"type":"http","asgi":{"version":"3.0","spec_version":"2.4"},
            "http_version":"1.1","method":"GET","scheme":"http","path":"/work",
            "raw_path":b"/work","root_path":"","query_string":b"","headers":[],
            "server":("synthetic",80),"client":("synthetic",1234)}


async def receive():
    await asyncio.Event().wait()


@pytest.mark.asyncio
async def test_integrated_drain_and_telemetry_remain_distinct_and_fail_closed(monkeypatch):
    guard=MemoryGuard(enabled=False)
    observations=[]
    monkeypatch.setattr(request_metrics,"memory_guard",guard)
    monkeypatch.setattr(prometheus,"memory_guard",guard)
    monkeypatch.setattr(prometheus.concurrency_controller,"active_count",0)
    monkeypatch.setattr(request_metrics.RequestMetricsMiddleware,"_record",
        staticmethod(lambda latency_sec, *, success: observations.append(success)))
    started=asyncio.Event()
    release_stream=asyncio.Event()
    callback_started=asyncio.Event()
    release_callback=asyncio.Event()
    release_detached=asyncio.Event()
    detached=[]
    calls=[]
    async def detached_work():
        await release_detached.wait()
    async def stream():
        yield b"first"
        await release_stream.wait()
        yield b"last"
    async def callback():
        callback_started.set()
        await release_callback.wait()
    async def endpoint(request):
        calls.append("accepted")
        detached.append(asyncio.create_task(detached_work()))
        return StreamingResponse(stream(),background=BackgroundTask(callback))
    app=Starlette(routes=[Route("/work",endpoint)])
    app.add_middleware(request_metrics.RequestMetricsMiddleware)
    gate=DrainAdmissionGate(app)
    original=[]
    async def send(event):
        original.append(event)
        if event["type"]=="http.response.body" and event.get("body")==b"first":
            started.set()
    task=asyncio.create_task(gate(scope(),receive,send))
    try:
        await asyncio.wait_for(started.wait(),2)
        metrics=prometheus.render_prometheus(include_provider_detail=False)
        assert "inference_active_requests 0\n" in metrics
        assert "inference_active_trading_consult_requests 0\n" in metrics
        assert "inference_active_guarded_http_requests 1\n" in metrics
        snap=_set(gate, True)
        assert snap.active_http==1 and not snap.asgi_quiescent
        refused=[]
        async def refused_send(event):
            refused.append(event)
        await gate(scope(),receive,refused_send)
        assert refused[0]["status"]==503
        assert calls==["accepted"] and observations==[]
        release_stream.set()
        await asyncio.wait_for(callback_started.wait(),2)
        assert gate.snapshot().active_http==1
        assert guard.describe()["in_flight"]==1
        release_callback.set()
        await asyncio.wait_for(task,2)
        assert guard.describe()["in_flight"]==0
        assert observations==[True]
        snap=gate.snapshot()
        assert snap.asgi_quiescent
        assert not detached[0].done()
        assert snap.background_coverage=="untracked"
        assert snap.restart_authorized is False
        metrics=prometheus.render_prometheus(include_provider_detail=False)
        assert "inference_active_guarded_http_requests 0\n" in metrics
        # Even zero both counters + closed gate is NOT a safe restart receipt.
        assert snap.restart_authorized is False
    finally:
        release_stream.set()
        release_callback.set()
        release_detached.set()
        await task
        await asyncio.gather(*detached)
