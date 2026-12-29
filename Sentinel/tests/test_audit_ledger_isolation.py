"""Audit-ledger isolation + missing-ledger health-fail regressions.

Incident 2026-12-28: pytest run from the live Sentinel directory deleted
the production ``logs/audit.jsonl`` (1,211 entries) because conftest
removed that cwd-relative path, and /health then reported the missing
ledger as vacuous-valid. These tests run in tmp only and never touch a
cwd-relative ledger.
"""

import os
import tempfile
from pathlib import Path

from sentinel.audit.audit_logger import AuditLogger

_KEY = "sentinel-pytest-audit-key-not-for-deployment"


def test_conftest_forces_tmp_isolated_audit_path() -> None:
    configured = os.environ["SENTINEL_AUDIT_LOG_FILE_PATH"]
    path = Path(configured)
    assert path.is_absolute()
    assert path.name == "audit.jsonl"
    assert str(path).startswith(tempfile.gettempdir())
    assert configured != "logs/audit.jsonl"


def test_missing_ledger_fails_verification(tmp_path) -> None:
    logger = AuditLogger(
        log_path=str(tmp_path / "audit.jsonl"), signing_key=_KEY
    )
    assert logger.entry_count() == 0
    assert logger.verify_integrity() is False
    snap = logger.verify_integrity_snapshot()
    assert snap["valid"] is False
    assert snap["entries"] == 0


def test_present_ledger_verifies_after_append(tmp_path) -> None:
    log_path = tmp_path / "audit.jsonl"
    logger = AuditLogger(log_path=str(log_path), signing_key=_KEY)
    logger.append("TEST_EVENT", actor_id="pytest")
    assert log_path.exists()
    assert logger.entry_count() == 1
    assert logger.verify_integrity() is True
    snap = logger.verify_integrity_snapshot()
    assert snap["valid"] is True
    assert snap["entries"] == 1


def test_deleted_ledger_fails_after_being_valid(tmp_path) -> None:
    log_path = tmp_path / "audit.jsonl"
    logger = AuditLogger(log_path=str(log_path), signing_key=_KEY)
    logger.append("TEST_EVENT", actor_id="pytest")
    assert logger.verify_integrity() is True
    log_path.unlink()
    assert logger.verify_integrity() is False
    assert logger.verify_integrity_snapshot()["valid"] is False
