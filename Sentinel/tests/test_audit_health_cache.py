"""Sentinel audit health must be cached, honest about its timestamp, and still fail on corruption."""
import json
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
    key = api_main.audit_logger.signing_key.decode("utf-8")
    logger = AuditLogger(str(path), signing_key=key)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")

    monkeypatch.setattr(api_main.audit_logger, "log_path", str(path))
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


def test_old_unchanged_cache_skips_full_rescan_and_tail_stays_incremental(tmp_path):
    path = tmp_path / "audit.jsonl"
    logger = AuditLogger(str(path), signing_key=KEY)
    logger.log_event("e1", "TASK_CREATE", "actor", "CREATE", "POL", "ACCEPTED")
    first = logger.verify_integrity_snapshot(max_age_seconds=0.001)
    assert first["valid"] is True and first["cached"] is False
    old = logger.verify_integrity_snapshot(max_age_seconds=0.001)
    assert old["valid"] is True and old["cached"] is True
    assert old["checked_at"] == first["checked_at"]

    logger.log_event("e2", "ACTION_RUN", "actor", "EXEC", "POL", "SUCCESS")
    grew = logger.verify_integrity_snapshot(max_age_seconds=0.001)
    assert grew["valid"] is True and grew["cached"] is False
    assert grew["entries"] == 2
    cached_again = logger.verify_integrity_snapshot(max_age_seconds=0.001)
    assert cached_again["cached"] is True and cached_again["entries"] == 2
