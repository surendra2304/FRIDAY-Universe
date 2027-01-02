"""IntelX /health runs probes together, bounds them, and does not repeat heavy probes."""
from __future__ import annotations

import asyncio
import time
from types import SimpleNamespace

import pytest

from intelx.api.v1 import health as health_module


@pytest.mark.asyncio
async def test_health_runs_probes_together_and_caches_success(monkeypatch, tmp_path):
    settings = SimpleNamespace(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        INFERENCE_URL="https://inference.example/v1",
        INFERENCE_API_KEY="test-key",
        DATA_DIR=str(tmp_path),
        storage_backend="oracle",
        is_production=lambda: True,
    )
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)
    calls = {"db": 0, "provider": 0, "research": 0}

    async def db():
        calls["db"] += 1
        await asyncio.sleep(0.08)
        return True

    async def provider(_settings):
        calls["provider"] += 1
        await asyncio.sleep(0.08)
        return {"state": "ok", "evidence": "provider ok"}

    async def research():
        calls["research"] += 1
        await asyncio.sleep(0.08)
        return {"state": "ok", "evidence": "research ok"}

    monkeypatch.setattr(health_module, "_probe_database", db)
    monkeypatch.setattr(health_module, "_probe_model_provider", provider)
    monkeypatch.setattr(health_module, "_probe_research", research)
    health_module._HEALTH_CACHE.clear()

    started = time.monotonic()
    first = await health_module.health()
    first_elapsed = time.monotonic() - started
    assert first.status_code == 200
    # Sequential would be >=0.24s; together is about one probe.
    assert first_elapsed < 0.2, f"health took {first_elapsed:.3f}s"

    started = time.monotonic()
    second = await health_module.health()
    second_elapsed = time.monotonic() - started
    assert second.status_code == 200
    assert calls["provider"] == 1 and calls["research"] == 1
    assert calls["db"] == 1  # healthy DB probe is ok-cached briefly
    assert second_elapsed < 0.2
    print(f"health_parallel first={first_elapsed:.3f}s cached_second={second_elapsed:.3f}s")


@pytest.mark.asyncio
async def test_health_bounds_a_slow_research_probe(monkeypatch, tmp_path):
    settings = SimpleNamespace(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        INFERENCE_URL="https://inference.example/v1",
        INFERENCE_API_KEY="test-key",
        DATA_DIR=str(tmp_path),
        storage_backend="oracle",
        is_production=lambda: True,
    )
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)
    monkeypatch.setattr(health_module, "_HEALTH_PROBE_TIMEOUT_SECONDS", 0.1)
    monkeypatch.setattr(health_module, "_HEALTH_RESEARCH_CACHE_SECONDS", 0.0)
    monkeypatch.setattr(health_module, "_HEALTH_PROVIDER_CACHE_SECONDS", 0.0)
    health_module._HEALTH_CACHE.clear()

    async def db():
        return True

    async def provider(_settings):
        return {"state": "ok", "evidence": "provider ok"}

    async def slow_research():
        await asyncio.sleep(5)
        return {"state": "ok", "evidence": "late"}

    monkeypatch.setattr(health_module, "_probe_database", db)
    monkeypatch.setattr(health_module, "_probe_model_provider", provider)
    monkeypatch.setattr(health_module, "_probe_research", slow_research)

    started = time.monotonic()
    response = await health_module.health()
    elapsed = time.monotonic() - started
    assert elapsed < 0.5, f"slow research stalled health for {elapsed:.2f}s"
    assert response.status_code == 503
    body = response.body.decode()
    assert "RESEARCH_PROBE_UNAVAILABLE" in body
    print(f"health_slow_probe bounded_elapsed={elapsed:.3f}s")
