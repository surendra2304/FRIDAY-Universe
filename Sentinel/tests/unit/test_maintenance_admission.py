"""Native ASGI foreground lifecycle proof; no real service/DB/provider."""
import asyncio

import httpx
import pytest
from starlette.responses import JSONResponse

from sentinel.apps.api.maintenance_admission import (
    MaintenanceAdmission,
    MaintenanceAdmissionMiddleware,
)


def test_close_generation_invalidates_reopen_and_refuses_global_authority():
    gate = MaintenanceAdmission()
    assert gate.receipt()["local_foreground_quiescent"] is False
    token = gate.admit("http")
    gen = gate.close_admission()
    assert gate.close_admission() == gen
    assert gate.admit("http") is None
    assert gate.receipt()["active_http"] == 1
    assert not gate.reopen_admission(expected_generation=gen + 1)
    gate.release(token)
    proof = gate.receipt()
    assert proof["local_foreground_quiescent"] is True
    assert proof["background_work_verified"] is False
    assert proof["fleet_quiescent"] is False
    assert proof["maintenance_authorized"] is False
    assert gate.reopen_admission(expected_generation=gen)
    assert gate.receipt()["generation"] != gen
    assert not gate.receipt()["local_foreground_quiescent"]
    with pytest.raises(ValueError):
        gate.release(token)


def test_admitted_http_finishes_while_new_requests_are_denied():
    async def scenario():
        gate = MaintenanceAdmission()
        started = asyncio.Event()
        finish = asyncio.Event()
        calls = 0

        async def downstream(scope, receive, send):
            nonlocal calls
            calls += 1
            started.set()
            await finish.wait()
            await JSONResponse({"ok": True})(scope, receive, send)

        app = MaintenanceAdmissionMiddleware(downstream, gate=gate)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as client:
            existing = asyncio.create_task(client.get("/fixture"))
            await asyncio.wait_for(started.wait(), 1)
            gen = gate.close_admission()
            r = await client.get("/health")
            assert r.status_code == 503 and calls == 1
            receipt = await gate.wait_local_quiescent(generation=gen, timeout=0.01)
            assert receipt["wait_result"] == "timeout" and receipt["active_http"] == 1
            finish.set()
            assert (await asyncio.wait_for(existing, 1)).status_code == 200
            local = await gate.wait_local_quiescent(generation=gen, timeout=0.5)
            assert local["wait_result"] == "local_foreground_only"
            assert local["active_http"] == 0 and local["fleet_quiescent"] is False
            assert gate.reopen_admission(expected_generation=gen)
            stale = await gate.wait_local_quiescent(generation=gen, timeout=0.5)
            assert stale["wait_result"] == "generation_invalidated"
            assert (await client.get("/fixture")).status_code == 200 and calls == 2

    asyncio.run(scenario())


def test_cancellation_releases_foreground_without_fabricating_global_drain():
    async def scenario():
        gate = MaintenanceAdmission()
        started = asyncio.Event()

        async def downstream(scope, receive, send):
            started.set()
            await asyncio.Future()

        app = MaintenanceAdmissionMiddleware(downstream, gate=gate)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://fixture") as client:
            ongoing = asyncio.create_task(client.get("/fixture"))
            await asyncio.wait_for(started.wait(), 1)
            gen = gate.close_admission()
            ongoing.cancel()
            with pytest.raises(asyncio.CancelledError):
                await ongoing
            result = await gate.wait_local_quiescent(generation=gen, timeout=0.1)
            assert result["local_foreground_quiescent"]
            assert not result["fleet_quiescent"] and not result["maintenance_authorized"]

    asyncio.run(scenario())


def test_existing_websocket_settles_and_new_handshake_is_refused():
    async def scenario():
        gate = MaintenanceAdmission()
        started = asyncio.Event()
        finish = asyncio.Event()
        existing_messages = []
        new_messages = []

        async def downstream(scope, receive, send):
            started.set()
            await send({"type": "websocket.accept"})
            await finish.wait()
            await send({"type": "websocket.close", "code": 1000})

        async def receive():
            raise AssertionError("No message consumption in fixture")

        async def send_existing(message):
            existing_messages.append(message)

        async def send_new(message):
            new_messages.append(message)

        app = MaintenanceAdmissionMiddleware(downstream, gate=gate)
        scope = {"type": "websocket", "path": "/fixture"}
        existing = asyncio.create_task(app(scope, receive, send_existing))
        await asyncio.wait_for(started.wait(), 1)
        gen = gate.close_admission()
        await app(scope, receive, send_new)
        assert new_messages == [{"type": "websocket.close", "code": 1013}]
        assert gate.receipt()["active_websocket"] == 1
        finish.set()
        await asyncio.wait_for(existing, 1)
        assert existing_messages[-1] == {"type": "websocket.close", "code": 1000}
        result = await gate.wait_local_quiescent(generation=gen, timeout=0.5)
        assert result["local_foreground_quiescent"] and result["active_websocket"] == 0
        assert not result["background_work_verified"] and not result["fleet_quiescent"]

    asyncio.run(scenario())
