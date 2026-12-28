"""Sentinel audit health must be cached, honest about its timestamp, and still fail on corruption."""
import asyncio
import json
import os
import threading
from datetime import datetime
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sentinel.apps.api import main as api_main
from sentinel.apps.api.main import app
from sentinel.audit.audit_logger import AuditLogger

KEY = "super-secure-audit-secret-key-32b-length"


def _client() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


def test_audit_snapshot_caches_and_verifies_new_entries_incrementally(tmp_path):
    path = tmp_path / "audit.jsonl"
    logger = AuditLogger(str(path), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    logger.log_event("e2", "ACTION_RUN", "actor", "EXEC", "POL", "SUCCESS")

    first = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert first["valid"] is True
    assert first["entries"] == 2
    assert first["cached"] is False

    second = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert second["valid"] is True
    assert second["cached"] is True
    assert second["checked_at"] == first["checked_at"]

    logger.log_event("e3", "ACTION_RUN", "actor", "EXEC", "POL", "SUCCESS")
    third = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert third["valid"] is True
    assert third["entries"] == 3
    assert third["cached"] is False

    lines = path.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace("TASK_CREATE", "TAMPERED")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    broken = logger.verify_integrity_snapshot(max_age_seconds=0.0)
    assert broken["valid"] is False


@pytest.mark.asyncio
async def test_health_reports_cache_timestamp_and_real_failure(monkeypatch, tmp_path):
    path = tmp_path / "audit.jsonl"
    logger = AuditLogger(str(path), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")

    monkeypatch.setattr(api_main, "audit_logger", logger)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    async with _client() as client:
        first = await client.get("/health")
        second = await client.get("/health")
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    first_body = first.json()
    second_body = second.json()
    assert first_body["audit_verification_cached"] is False
    assert second_body["audit_verification_cached"] is True
    assert second_body["audit_checked_at"] == first_body["audit_checked_at"]
    checked_at = datetime.fromisoformat(second_body["audit_checked_at"])
    assert checked_at.tzinfo is not None
    assert "cached result checked at" in second_body["capabilities"]["audit_chain"]["evidence"]

    lines = path.read_text(encoding="utf-8").splitlines()
    lines[0] = lines[0].replace("TASK_CREATE", "TAMPERED")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 0.0)
    async with _client() as client:
        broken = await client.get("/health")
    assert broken.status_code == 503
    broken_body = broken.json()
    assert broken_body["audit_chain_valid"] is False
    assert broken_body["status"] == "degraded"


def test_fresh_unchanged_cache_and_tail_are_incremental_but_expiry_rechecks(tmp_path, monkeypatch):
    path = tmp_path / "audit.jsonl"
    logger = AuditLogger(str(path), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    scans = []
    original = logger._verify_bytes

    def counted(raw, seq, prev_hash):
        scans.append(seq)
        return original(raw, seq, prev_hash)

    monkeypatch.setattr(logger, "_verify_bytes", counted)
    first = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert first["valid"] is True and first["cached"] is False
    fresh = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert fresh["valid"] is True and fresh["cached"] is True
    assert fresh["checked_at"] == first["checked_at"]
    assert scans == [0]

    # Expire deterministically without sleeping or changing the ledger.
    logger._verify_cache["monotonic"] -= 60.0
    old_mono = logger._verify_cache["monotonic"]
    refreshed = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert refreshed["valid"] is True and refreshed["cached"] is False
    assert refreshed["entries"] == 1
    assert scans == [0, 0]
    assert logger._verify_cache["monotonic"] > old_mono
    assert logger.verify_integrity_snapshot(max_age_seconds=30.0)["cached"] is True

    logger.log_event("e2", "ACTION_RUN", "actor", "EXEC", "POL", "SUCCESS")
    grew = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert grew["valid"] is True and grew["cached"] is False
    assert grew["entries"] == 2
    assert scans == [0, 0, 1]
    cached_again = logger.verify_integrity_snapshot(max_age_seconds=30.0)
    assert cached_again["cached"] is True and cached_again["entries"] == 2
    assert scans == [0, 0, 1]
    forced = logger.verify_integrity_snapshot(max_age_seconds=0.0)
    assert forced["valid"] is True and forced["cached"] is False
    assert scans == [0, 0, 1, 0]


@pytest.mark.asyncio
async def test_quiet_expired_ledger_health_reverifies_and_recovers(monkeypatch, tmp_path):
    logger = AuditLogger(str(tmp_path / "synthetic.jsonl"), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    monkeypatch.setattr(api_main, "audit_logger", logger)
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    async with _client() as client:
        first = await client.get("/health")
        assert first.status_code == 200
        logger._verify_cache["monotonic"] -= 60
        refresh = await client.get("/health")
        assert refresh.status_code == 200, refresh.text
        assert refresh.json()["audit_verification_cached"] is False
        assert refresh.json()["audit_chain_entries"] == 1
        cached = await client.get("/health")
        assert cached.status_code == 200
        assert cached.json()["audit_verification_cached"] is True
        assert cached.json()["audit_checked_at"] == refresh.json()["audit_checked_at"]
        receipt = await client.post("/api/v1/friday/status", json={"action":"health","task_id":"synthetic-quiet"})
        assert receipt.status_code == 200 and receipt.json()["status"] == "SUCCESS"


@pytest.mark.asyncio
async def test_expired_synthetic_ledger_invalid_and_read_error_fail_closed(monkeypatch, tmp_path):
    path = tmp_path / "synthetic-invalid.jsonl"
    logger = AuditLogger(str(path), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    assert logger.verify_integrity_snapshot()["valid"] is True
    before = path.stat()
    data = path.read_text(encoding="utf-8")
    changed = data.replace("TASK_CREATE", "TASK_BROKEN")
    assert len(changed) == len(data) and changed != data
    path.write_text(changed, encoding="utf-8")
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
    logger._verify_cache["monotonic"] -= 60
    monkeypatch.setattr(api_main, "audit_logger", logger)
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    async with _client() as client:
        response = await client.get("/health")
        assert response.status_code == 503 and response.json()["audit_chain_valid"] is False
        assert logger._verify_cache["valid"] is False

    fresh = AuditLogger(str(tmp_path / "synthetic-read-error.jsonl"), signing_key=KEY)
    fresh.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    assert fresh.verify_integrity_snapshot()["valid"] is True
    fresh._verify_cache["monotonic"] -= 60
    monkeypatch.setattr(api_main, "audit_logger", fresh)
    def read_error(*args, **kwargs):
        raise OSError("synthetic read failure")
    monkeypatch.setattr(fresh, "_verify_bytes", read_error)
    async with _client() as client:
        result = await client.get("/health")
        assert result.status_code == 503
        assert result.json()["audit_chain_entries"] == -1
        assert result.json()["capabilities"]["audit_chain"]["detail"] == "AUDIT_CHECK_FAILED"
        assert fresh._verify_cache["valid"] is False


@pytest.mark.asyncio
async def test_expired_scan_deadline_never_fabricates_freshness(monkeypatch, tmp_path):
    logger = AuditLogger(str(tmp_path / "synthetic-deadline.jsonl"), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    first = logger.verify_integrity_snapshot()
    assert first["valid"] is True
    logger._verify_cache["monotonic"] -= 60
    old_mono = logger._verify_cache["monotonic"]
    entered, release = threading.Event(), threading.Event()
    real_verify = logger._verify_bytes

    def blocked_verify(*args):
        entered.set()
        if not release.wait(3.0):
            raise TimeoutError("synthetic blocked verification")
        return real_verify(*args)

    monkeypatch.setattr(logger, "_verify_bytes", blocked_verify)
    monkeypatch.setattr(api_main, "audit_logger", logger)
    monkeypatch.setattr(api_main, "_storage_is_durable", lambda: True)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_CACHE_SECONDS", 30.0)
    monkeypatch.setattr(api_main, "HEALTH_AUDIT_DEADLINE_SECONDS", 0.15)
    try:
        async with _client() as client:
            response = await client.get("/health")
            assert entered.is_set()
            assert response.status_code == 503
            assert response.json()["capabilities"]["audit_chain"]["detail"] == "AUDIT_CHECK_TIMEOUT"
            assert logger._verify_cache["monotonic"] == old_mono
            assert logger._verify_cache["checked_at"] == first["checked_at"]
    finally:
        release.set()
    # Caller timeout cannot cancel arbitrary underlying I/O: the actual
    # verification may finish after release. Only then can cache be renewed.
    verified = await asyncio.to_thread(logger.verify_integrity_snapshot, 30.0)
    assert verified["valid"] is True
    assert logger._verify_cache["monotonic"] > old_mono
