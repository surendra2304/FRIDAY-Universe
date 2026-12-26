"""Native exact middleware mounted on synthetic Starlette routes; no provider."""
import asyncio

import pytest
from starlette.applications import Starlette
from starlette.responses import StreamingResponse, PlainTextResponse
from starlette.routing import Route

from app.middleware import request_metrics as request_module
from app.observability import prometheus as prometheus_module
from app.utils.memory_guard import MemoryGuard


def _scope(path="/work"):
    return {
        "type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
        "http_version": "1.1", "method": "GET", "scheme": "http",
        "path": path, "raw_path": path.encode(), "root_path": "",
        "query_string": b"", "headers": [], "server": ("test", 80),
        "client": ("test", 1234),
    }


async def _receive():
    # A live simulated connection. No network and no immediate disconnect.
    await asyncio.Event().wait()


@pytest.fixture
def measured(monkeypatch):
    guard = MemoryGuard(enabled=False)
    observations = []
    monkeypatch.setattr(request_module, "memory_guard", guard)
    monkeypatch.setattr(
        request_module.RequestMetricsMiddleware, "_record",
        staticmethod(lambda latency_sec, *, success: observations.append((latency_sec, success))),
    )
    return guard, observations


def mounted(endpoint, path="/work"):
    app = Starlette(routes=[Route(path, endpoint)])
    app.add_middleware(request_module.RequestMetricsMiddleware)
    return app


@pytest.mark.asyncio
async def test_streaming_lifetime_keeps_guard_active_until_body_and_callback_done(measured):
    from starlette.background import BackgroundTask
    guard, observations = measured
    first_body = asyncio.Event()
    finish_stream = asyncio.Event()
    callback_entered = asyncio.Event()
    finish_callback = asyncio.Event()
    async def stream():
        yield b"first"
        await finish_stream.wait()
        yield b"last"
    async def callback():
        callback_entered.set()
        await finish_callback.wait()
    async def endpoint(request):
        return StreamingResponse(stream(), background=BackgroundTask(callback))
    async def send(event):
        if event["type"] == "http.response.body" and event.get("body") == b"first":
            first_body.set()
    task = asyncio.create_task(mounted(endpoint)(_scope(), _receive, send))
    try:
        await asyncio.wait_for(first_body.wait(), 2)
        assert guard.describe()["in_flight"] == 1, "PREMATURE_STREAM_IDLE"
        assert observations == []
        finish_stream.set()
        await asyncio.wait_for(callback_entered.wait(), 2)
        assert guard.describe()["in_flight"] == 1
        assert observations == []
    finally:
        finish_stream.set()
        finish_callback.set()
        await asyncio.wait_for(task, 2)
    assert guard.describe()["in_flight"] == 0
    assert len(observations) == 1 and observations[0][1] is True


@pytest.mark.asyncio
async def test_cancelled_request_releases_guard_and_records_failure(measured):
    guard, observations = measured
    entered = asyncio.Event()
    async def endpoint(request):
        entered.set()
        await asyncio.Event().wait()
    async def send(event):
        pass
    task = asyncio.create_task(mounted(endpoint)(_scope(), _receive, send))
    await asyncio.wait_for(entered.wait(), 2)
    assert guard.describe()["in_flight"] == 1
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert guard.describe()["in_flight"] == 0, "CANCELLED_GUARD_LEAK"
    assert len(observations) == 1 and observations[0][1] is False


@pytest.mark.asyncio
async def test_failure_after_headers_records_once_and_releases_guard(measured):
    guard, observations = measured
    async def stream():
        yield b"part"
        raise RuntimeError("synthetic stream failure")
    async def endpoint(request):
        return StreamingResponse(stream())
    async def send(event):
        pass
    with pytest.raises(RuntimeError, match="synthetic stream failure"):
        await mounted(endpoint)(_scope(), _receive, send)
    assert guard.describe()["in_flight"] == 0
    assert len(observations) == 1 and observations[0][1] is False


@pytest.mark.asyncio
@pytest.mark.parametrize("status,success", [(200, True), (404, True), (503, False)])
async def test_status_compatibility_and_each_completed_response_once(measured,status,success):
    guard, observations = measured
    async def endpoint(request):
        return PlainTextResponse("synthetic", status_code=status)
    async def send(event):
        pass
    await mounted(endpoint)(_scope(), _receive, send)
    assert guard.describe()["in_flight"] == 0
    assert len(observations) == 1 and observations[0][1] is success


@pytest.mark.asyncio
async def test_monitoring_exclusion_is_preserved(measured):
    guard, observations = measured
    async def endpoint(request):
        assert guard.describe()["in_flight"] == 0
        return PlainTextResponse("ok")
    async def send(event):
        pass
    await mounted(endpoint, "/health")(_scope("/health"), _receive, send)
    assert observations == []
    assert guard.describe()["in_flight"] == 0


def test_prometheus_legacy_consult_value_and_guarded_http_count_are_distinct(measured,monkeypatch):
    guard, _ = measured
    monkeypatch.setattr(prometheus_module, "memory_guard", guard)
    monkeypatch.setattr(prometheus_module.concurrency_controller, "active_count", 3)
    guard.request_started()
    try:
        metrics = prometheus_module.render_prometheus(include_provider_detail=False)
        lines = set(metrics.splitlines())
        assert "inference_active_requests 3" in lines
        assert "inference_active_trading_consult_requests 3" in lines
        assert "inference_active_guarded_http_requests 1" in lines
        assert "Legacy gauge: active trading consultation executions only" in metrics
        assert "excludes detached tasks" in metrics
    finally:
        guard.request_finished()
