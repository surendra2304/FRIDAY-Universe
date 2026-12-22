"""Sentinel /health must return a fast, honest 503 when the audit probe is slow."""
import asyncio
import json
import time

from fastapi.responses import JSONResponse

from sentinel.apps.api import main as api_main


def test_health_returns_fast_503_when_audit_probe_exceeds_deadline(monkeypatch):
    class _SlowAudit:
        def verify_integrity(self):
            time.sleep(1.0)
            return True

        def entry_count(self):
            return 0

    monkeypatch.setattr(api_main, "HEALTH_AUDIT_DEADLINE_SECONDS", 0.05)
    monkeypatch.setattr(api_main, "audit_logger", _SlowAudit())

    loop = asyncio.new_event_loop()
    try:
        started = time.monotonic()
        response = loop.run_until_complete(api_main.health_check())
        elapsed = time.monotonic() - started
    finally:
        loop.close()

    assert elapsed < 0.5
    assert isinstance(response, JSONResponse)
    assert response.status_code == 503
    body = json.loads(response.body)
    assert body["status"] == "degraded"
    assert body["capabilities"]["audit_chain"]["state"] == "unavailable"
    assert body["capabilities"]["audit_chain"]["detail"] == "AUDIT_CHECK_TIMEOUT"
    assert body["error"] == "TimeoutError"
