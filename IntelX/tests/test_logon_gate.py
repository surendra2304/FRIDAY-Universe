"""Host-wide Oracle logon gate: cap, jittered retry, bounded failure, pool reuse."""
from __future__ import annotations

import asyncio
import os
import socket
import time

import pytest

import intelx.db.oracle_logon_gate as gate


def _unused_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_transient_markers_cover_listener_refusals():
    for marker in ("DPY-6005", "DPY-6000", "ORA-12523", "ORA-12170", "ORA-12537"):
        assert gate.is_transient_listener_error(Exception(marker))
    assert not gate.is_transient_listener_error(Exception("ORA-01017: invalid credential"))


@pytest.mark.asyncio
async def test_host_and_agent_slots_cap_concurrent_new_logons(monkeypatch, tmp_path):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", "2")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_AGENT_SLOTS", "1")
    active = 0
    max_active = 0
    per_agent = {"a": 0, "b": 0}
    max_per_agent = {"a": 0, "b": 0}

    async def fake_connect(**params):
        nonlocal active, max_active
        agent = params["agent"]
        active += 1
        per_agent[agent] += 1
        max_active = max(max_active, active)
        max_per_agent[agent] = max(max_per_agent[agent], per_agent[agent])
        await asyncio.sleep(0.04)
        active -= 1
        per_agent[agent] -= 1
        return object()

    async def open_one(agent):
        return await gate.connect_oracle_async(
            fake_connect, {"agent": agent}, agent=agent, attempts=1, total_budget_seconds=3.0
        )

    results = await asyncio.gather(*(open_one(a) for a in ["a", "b"] * 4))
    assert len(results) == 8
    assert max_active <= 2, f"host opened {max_active} new logons at once"
    assert max_per_agent["a"] == 1 and max_per_agent["b"] == 1


@pytest.mark.asyncio
async def test_retry_uses_jittered_backoff_for_listener_refusals(monkeypatch, tmp_path):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_ATTEMPTS", "3")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BACKOFF_SECONDS", "0.25")
    sleeps: list[float] = []

    async def fake_sleep(delay):
        sleeps.append(delay)

    monkeypatch.setattr(gate, "_sleep_async", fake_sleep)
    calls = {"n": 0}

    async def fake_connect(**_params):
        calls["n"] += 1
        if calls["n"] < 3:
            raise Exception("DPY-6005: cannot connect to database\nDPY-6000: Listener refused")
        return "connected"

    result = await gate.connect_oracle_async(fake_connect, {}, agent="intelx")
    assert result == "connected"
    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert 0.25 * 0.85 <= sleeps[0] <= 0.25 * 1.25
    assert 0.5 * 0.85 <= sleeps[1] <= 0.5 * 1.25


@pytest.mark.asyncio
async def test_auth_error_is_not_retried_and_never_waits(monkeypatch, tmp_path):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    calls = {"n": 0}

    async def fake_connect(**_params):
        calls["n"] += 1
        raise Exception("ORA-01017: invalid username/password")

    with pytest.raises(Exception, match="ORA-01017"):
        await gate.connect_oracle_async(fake_connect, {}, agent="intelx")
    assert calls["n"] == 1


@pytest.mark.asyncio
async def test_blocked_port_fails_fast_with_retry_count(monkeypatch, tmp_path):
    oracledb = pytest.importorskip("oracledb")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_ATTEMPTS", "3")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BACKOFF_SECONDS", "0.02")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BUDGET_SECONDS", "1.0")
    calls = {"n": 0}

    async def counting_connect(**params):
        calls["n"] += 1
        return await oracledb.connect_async(**params)

    started = time.monotonic()
    with pytest.raises(Exception):
        await gate.connect_oracle_async(
            counting_connect,
            {"user": "u", "password": "p", "dsn": f"127.0.0.1:{_unused_port()}/svc", "tcp_connect_timeout": 0.5},
            agent="intelx",
        )
    elapsed = time.monotonic() - started
    assert calls["n"] == 3
    assert elapsed < 1.2, f"blocked-port retry took {elapsed:.2f}s"
    print(f"blocked_port_retry elapsed={elapsed:.3f}s attempts={calls['n']}")


@pytest.mark.asyncio
async def test_existing_pooled_session_serves_while_new_logons_are_refused(monkeypatch, tmp_path):
    pytest.importorskip("aiosqlite")
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine

    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_ATTEMPTS", "2")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BACKOFF_SECONDS", "0.02")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BUDGET_SECONDS", "0.5")
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.connect() as conn:
            assert (await conn.execute(text("SELECT 1"))).scalar() == 1

        async def refused(**params):
            raise Exception("DPY-6005: cannot connect to database")

        started = time.monotonic()
        with pytest.raises(Exception, match="DPY-6005"):
            await gate.connect_oracle_async(refused, {}, agent="intelx")
        refused_elapsed = time.monotonic() - started

        started = time.monotonic()
        async with engine.connect() as conn:
            assert (await conn.execute(text("SELECT 1"))).scalar() == 1
        pooled_elapsed = time.monotonic() - started
        assert pooled_elapsed < 0.2
        assert refused_elapsed < 0.5
        print(f"pooled_session elapsed={pooled_elapsed:.4f}s refused_new_logon elapsed={refused_elapsed:.3f}s")
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_hung_connect_attempt_times_out_and_releases_slots(monkeypatch, tmp_path):
    """A connect call that never returns must not pin host/agent gate slots."""
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_GATE_DIR", str(tmp_path))
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_CONNECT_TIMEOUT_SECONDS", "0.1")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_ATTEMPTS", "1")
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_BUDGET_SECONDS", "1.0")
    hung_started = asyncio.Event()

    async def hanging_connect(**_params):
        hung_started.set()
        await asyncio.sleep(30)

    started = time.monotonic()
    with pytest.raises(gate.LogonGateConnectTimeout):
        await gate.connect_oracle_async(hanging_connect, {}, agent="futuris")
    elapsed = time.monotonic() - started
    assert hung_started.is_set()
    assert elapsed < 0.5, f"hung connect held slot for {elapsed:.2f}s"

    async def fast_connect(**_params):
        return "connected"

    result = await gate.connect_oracle_async(
        fast_connect, {}, agent="intelx", attempts=1, total_budget_seconds=0.5
    )
    assert result == "connected"
    print(f"hung_connect_timeout elapsed={elapsed:.3f}s slot_reused=ok")
