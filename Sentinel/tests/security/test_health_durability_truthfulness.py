"""Regression tests: /health and /ready must not imply a durable security record.

Sentinel's production manifest selects the in-memory storage backend. That made
two endpoints quietly misleading:

* ``audit_logger.verify_integrity()`` used to return True when the ledger file
  did not exist, so ``audit_chain_valid: true`` could mean "nothing was ever
  written" -- or that the ledger had been deleted. A missing ledger now
  fails verification and /health answers degraded/503.
* ``/ready`` derived ``storage_backend_configured`` from ``bool("memory")`` --
  a non-empty string is always truthy -- and so reported READY while findings,
  evidence and approvals were discarded on every redeploy.

``/api/v1/health/ready`` already failed closed here; these tests pin the same
truthfulness for the two endpoints that did not.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from sentinel.apps.api import main as api_main
from sentinel.apps.api.main import app
from sentinel.config.settings import EnvironmentType


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


@pytest.mark.asyncio
async def test_health_reports_memory_backend_as_non_durable(monkeypatch):
    monkeypatch.setattr(api_main.settings, "storage_backend", "memory")
    async with _client() as c:
        body = (await c.get("/health")).json()
    assert body["audit_durable"] is False
    assert body["audit_persistence_evidence"] == "in_memory_backend_lost_on_redeploy"


@pytest.mark.asyncio
async def test_health_reports_durable_backend_honestly(monkeypatch):
    monkeypatch.setattr(api_main.settings, "storage_backend", "oracle")
    async with _client() as c:
        body = (await c.get("/health")).json()
    assert body["audit_durable"] is True
    assert body["audit_persistence_evidence"] == "durable_store_configured"


@pytest.mark.asyncio
async def test_missing_audit_ledger_fails_health(monkeypatch, tmp_path):
    monkeypatch.setattr(api_main.audit_logger, "log_path", str(tmp_path / "missing.jsonl"))
    async with _client() as c:
        resp = await c.get("/health")
    # A missing (e.g. deleted) ledger is a failure, never vacuous-valid.
    assert resp.status_code == 503
    body = resp.json()
    assert body["status"] == "degraded"
    assert body["audit_chain_valid"] is False
    assert body["audit_chain_entries"] == 0
    assert body["audit_chain_vacuous"] is False


@pytest.mark.asyncio
async def test_populated_audit_chain_is_not_vacuous(monkeypatch, tmp_path):
    ledger = tmp_path / "audit.jsonl"
    ledger.write_text('{"entry_id": 1}\n{"entry_id": 2}\n\n', encoding="utf-8")
    monkeypatch.setattr(api_main.audit_logger, "log_path", str(ledger))
    async with _client() as c:
        body = (await c.get("/health")).json()
    assert body["audit_chain_entries"] == 2
    assert body["audit_chain_vacuous"] is False


@pytest.mark.asyncio
async def test_production_readiness_fails_closed_on_memory_backend(monkeypatch):
    monkeypatch.setattr(api_main.settings, "storage_backend", "memory")
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.PRODUCTION)
    async with _client() as c:
        body = (await c.get("/ready")).json()
    # The old check still passes trivially -- that is the bug being pinned.
    assert body["checks"]["storage_backend_configured"] is True
    assert body["checks"]["audit_durable"] is False
    assert body["ready"] is False
    assert body["status"] == "DEGRADED"


@pytest.mark.asyncio
async def test_production_readiness_ready_with_durable_backend(monkeypatch):
    monkeypatch.setattr(api_main.settings, "storage_backend", "oracle")
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.PRODUCTION)
    async with _client() as c:
        body = (await c.get("/ready")).json()
    assert body["checks"]["audit_durable"] is True


@pytest.mark.asyncio
async def test_non_production_readiness_keeps_memory_backend_acceptable(monkeypatch):
    """Dev/test must stay usable; only production demands a durable backend."""
    monkeypatch.setattr(api_main.settings, "storage_backend", "memory")
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.DEVELOPMENT)
    async with _client() as c:
        body = (await c.get("/ready")).json()
    assert body["checks"]["audit_durable"] is True


# Audit snapshot and status envelope: synthetic logger only, no audit store.
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import time


def _fresh_snapshot(**overrides):
    snapshot = {
        "valid": True, "entries": 12,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "cached": False, "cache_age_seconds": 0.0,
    }
    snapshot.update(overrides)
    return snapshot


def _without_snapshot_fields(*keys):
    snapshot = _fresh_snapshot()
    for key in keys:
        snapshot.pop(key)
    return snapshot


def _synthetic_snapshot(monkeypatch, value):
    def snapshot(**_):
        return value() if callable(value) else value
    monkeypatch.setattr(api_main, "audit_logger",
                        SimpleNamespace(verify_integrity_snapshot=snapshot))


@pytest.mark.asyncio
async def test_audit_snapshot_typed_freshness_contract(monkeypatch):
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    old = (datetime.now(timezone.utc) - timedelta(seconds=120)).isoformat()
    future = (datetime.now(timezone.utc) + timedelta(seconds=40)).isoformat()
    recent = (datetime.now(timezone.utc) - timedelta(seconds=2)).isoformat()
    malformed = "AUDIT_SNAPSHOT_MALFORMED"
    stale = "AUDIT_SNAPSHOT_STALE"
    cases = [
        (_fresh_snapshot(), 200, None),
        (_fresh_snapshot(cached=True, cache_age_seconds=2, checked_at=recent), 200, None),
        (_fresh_snapshot(checked_at=datetime.now(timezone.utc)), 200, None),
        (_fresh_snapshot(valid="false"), 503, malformed),
        (_fresh_snapshot(cached="false"), 503, malformed),
        (_fresh_snapshot(entries=-2), 503, malformed),
        (_fresh_snapshot(entries=True), 503, malformed),
        (_fresh_snapshot(cache_age_seconds=float("nan")), 503, malformed),
        (_fresh_snapshot(cache_age_seconds=-1), 503, malformed),
        (_fresh_snapshot(checked_at=None), 503, malformed),
        (_fresh_snapshot(checked_at=future), 503, malformed),
        (_fresh_snapshot(cached=True, cache_age_seconds=120, checked_at=old), 503, stale),
        (_fresh_snapshot(cached=True, cache_age_seconds=0, checked_at=old), 503, stale),
        (_fresh_snapshot(checked_at=old), 503, stale),
        (_fresh_snapshot(cache_age_seconds=120), 503, stale),
        (_fresh_snapshot(valid=False), 503, None),
        (_fresh_snapshot(entries=0), 200, None),
        (["not-a-snapshot"], 503, malformed),
        (_without_snapshot_fields("cached"), 503, malformed),
        (_without_snapshot_fields("cache_age_seconds"), 503, malformed),
        (_without_snapshot_fields("cached", "cache_age_seconds"), 503, malformed),
        (_without_snapshot_fields("valid"), 503, malformed),
        (_without_snapshot_fields("entries"), 503, malformed),
        (_without_snapshot_fields("checked_at"), 503, malformed),
        (_fresh_snapshot(cache_age_seconds=2), 503, malformed),
        (_fresh_snapshot(valid=True, entries=-1), 503, malformed),
        (_fresh_snapshot(valid=False, entries=-1), 503, "AUDIT_CHECK_FAILED"),
        (_fresh_snapshot(cache_age_seconds=10**1000), 503, "AUDIT_CHECK_FAILED"),
    ]
    async with _client() as client:
        for number, (snapshot, status, detail) in enumerate(cases):
            _synthetic_snapshot(monkeypatch, snapshot)
            response = await client.get("/health")
            body = response.json()
            assert response.status_code == status, (number, response.text)
            assert body["capabilities"]["audit_chain"].get("detail") == detail, number
            assert body["audit_chain_valid"] is (status == 200), number
            if status == 503:
                assert body["status"] == "degraded", number
                assert body["capabilities"]["audit_chain"]["state"] == "unavailable", number
            if isinstance(snapshot, dict) and snapshot.get("valid") is False and snapshot.get("entries") == -1:
                assert body["audit_chain_entries"] == -1
            if status == 200 and isinstance(snapshot, dict) and snapshot.get("entries") == 0:
                assert body["audit_chain_vacuous"] is True


@pytest.mark.asyncio
async def test_audit_snapshot_legacy_fallback_requires_typed_evidence(monkeypatch):
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    async with _client() as client:
        for valid, expected in ((True, 200), ("false", 503)):
            monkeypatch.setattr(api_main, "audit_logger", SimpleNamespace(
                verify_integrity=lambda: valid, entry_count=lambda: 5))
            result = await client.get("/health")
            assert result.status_code == expected
            assert result.json()["audit_chain_valid"] is (expected == 200)


@pytest.mark.asyncio
async def test_friday_status_preserves_failed_health_receipts(monkeypatch):
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_DEADLINE_SECONDS", 0.05)
    old = (datetime.now(timezone.utc) - timedelta(seconds=120)).isoformat()
    def timeout_snapshot():
        time.sleep(0.12)
        return _fresh_snapshot()
    cases = [
        (_fresh_snapshot(), "SUCCESS", None, 200),
        (_fresh_snapshot(valid=False), "FAILED", "AUDIT_CHAIN_INVALID", 503),
        (_fresh_snapshot(valid="false"), "FAILED", "AUDIT_SNAPSHOT_MALFORMED", 503),
        (_fresh_snapshot(cached=True, cache_age_seconds=120, checked_at=old),
         "FAILED", "AUDIT_SNAPSHOT_STALE", 503),
        (timeout_snapshot, "FAILED", "AUDIT_CHECK_TIMEOUT", 503),
        (_fresh_snapshot(valid=False, entries=-1), "FAILED", "AUDIT_CHECK_FAILED", 503),
    ]
    async with _client() as client:
        for snapshot, status, reason, health_code in cases:
            _synthetic_snapshot(monkeypatch, snapshot)
            response = await client.post("/api/v1/friday/status",
                json={"task_id":"fixture-status", "action":"health"})
            assert response.status_code == 200
            body = response.json()
            assert body["status"] == status
            assert body["target_agent"] == "sentinel" and body["task_id"] == "fixture-status"
            receipt = body["receipt"]
            assert receipt["requested_action"] == "health"
            assert receipt["authorization_decision"] == "AUTHORIZED"
            assert receipt["failure_reason"] == reason
            assert receipt["verification_evidence"]["health_http_status"] == health_code
            assert receipt["verification_evidence"]["health_status"] == (
                "ok" if status == "SUCCESS" else "degraded")


@pytest.mark.asyncio
async def test_friday_status_only_contract_and_nondurable_read(monkeypatch):
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: False)
    _synthetic_snapshot(monkeypatch, _fresh_snapshot())
    async with _client() as client:
        for action in ("status", "health", "ping", "report", "supervision_status", "  HEALTH  "):
            response = await client.post("/api/v1/friday/status",
                json={"task_id":"fixture-policy", "action":action})
            assert response.status_code == 200
            result = response.json()
            assert result["status"] == "SUCCESS"
            assert result["result"]["status"] == "degraded"
            assert result["receipt"]["requested_action"] == action.strip().lower()
            assert result["receipt"]["verification_evidence"]["audit_durable"] is False
            assert result["receipt"]["failure_reason"] is None
        result = (await client.post("/api/v1/friday/status", json={})).json()
        assert result["task_id"].startswith("sentinel_status_")
        assert result["receipt"]["requested_action"] == "status"
        assert (await client.post("/api/v1/friday/status",
            json={"action":"unsupported"})).status_code == 422
