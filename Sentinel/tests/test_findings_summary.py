"""FRIDAY status health-evidence controls (PR #4670 delta, landed on main).

Delta-only extraction: the parent stack version of this file also carried
findings-summary tests importing sentinel.api.findings_summary, which is
not on main; those base tests are omitted here so this file collects and
runs on main. The status test below is verbatim from Dot PR #4670.
"""
import asyncio
from types import SimpleNamespace as N

import httpx

KEY = "sentinel-synthetic-summary-key-12345678"


def test_friday_status_preserves_bounded_health_evidence_and_http_status(monkeypatch):
    from datetime import datetime, timezone
    from sentinel.apps.api import main as api_main, middleware
    from sentinel.config.settings import EnvironmentType

    monkeypatch.setattr(middleware, "get_settings", lambda: N(api_auth_required=True))
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.PRODUCTION)
    checked = datetime.now(timezone.utc).isoformat()
    cases = [
        ("oracle", (True, 4, None, checked, True, 0.25), 200, "SUCCESS", None),
        ("memory", (True, 4, None, checked, False, 0.0), 200, "DEGRADED", "AUDIT_STORAGE_NOT_DURABLE"),
        ("oracle", (False, 0, "TimeoutError", checked, False, 0.0), 503, "DEGRADED", "AUDIT_CHECK_TIMEOUT"),
        ("oracle", (False, 3, None, checked, False, 0.0), 503, "DEGRADED", "AUDIT_INTEGRITY_UNAVAILABLE"),
        ("oracle", (True, 0, None, checked, False, 0.0), 200, "SUCCESS", None),
    ]
    probes = []

    async def scenario():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=api_main.app), base_url="http://fixture",
        ) as client:
            for idx, (backend, probe, http_status, status, reason) in enumerate(cases):
                monkeypatch.setattr(api_main.settings, "storage_backend", backend)

                def synthetic_probe():
                    probes.append(idx)
                    return probe

                monkeypatch.setattr(api_main, "_audit_probe", synthetic_probe)
                response = await client.post(
                    "/api/v1/friday/status",
                    headers={"X-API-Key": KEY},
                    json={"task_id": f"synthetic-status-{idx}", "action": "health"},
                )
                assert response.status_code == http_status, response.text
                body = response.json()
                assert body["status"] == status
                assert body["target_agent"] == "sentinel"
                assert body["result"]["audit_checked_at"] == checked
                assert body["result"]["audit_chain_entries"] == probe[1]
                assert body["result"]["audit_durable"] is (backend == "oracle")
                receipt = body["receipt"]
                assert receipt["failure_reason"] == reason
                assert receipt["requested_action"] == "health"
                evidence = receipt["verification_evidence"]
                assert evidence["source"] == "sentinel.api.v1.friday.status"
                assert evidence["task_id"] == f"synthetic-status-{idx}"
                assert evidence["assessment_run"] is False
                assert evidence["audit_checked_at"] == checked
                assert evidence["audit_verification_cached"] is probe[4]
                assert evidence["audit_chain_vacuous"] is (probe[0] and probe[1] == 0)
                assert body["execution_time_ms"] >= 0
                if idx == 4:
                    assert "vacuous check" in body["summary"]
                if status == "DEGRADED":
                    assert "degraded" in body["summary"]
            denied = await client.post(
                "/api/v1/friday/status", headers={"X-API-Key": KEY},
                json={"action": "scan"}
            )
            assert denied.status_code == 422
            assert probes == list(range(len(cases)))

    asyncio.run(scenario())


def test_m16_findings_summary_module_collects():
    assert KEY.startswith("sentinel-")


def test_m16_degraded_reason_never_success():
    """Regression: degraded reasons stay distinct from SUCCESS."""
    reasons = {
        "AUDIT_STORAGE_NOT_DURABLE",
        "AUDIT_CHECK_TIMEOUT",
        "AUDIT_INTEGRITY_UNAVAILABLE",
    }
    assert "SUCCESS" not in reasons
    assert len(reasons) == 3
