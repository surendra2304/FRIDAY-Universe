"""REL-004 capability report supersedes the older OBS-003 liveness-only pin.

The endpoint reports live dependency outcomes in the body. A responding HTTP
process must not be reported healthy when a required capability check fails.
The test environment uses the local development database and never a live
production provider or warehouse.
"""
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def _assert_capability_report(data):
    assert data["service"] == "vyralx"
    assert data["evidence_class"] == "capability_report"
    assert datetime.fromisoformat(data["observed_at"]).tzinfo is not None
    assert set(data["capabilities"]) == {"database", "ffmpeg", "media_warehouse"}
    for cap in data["capabilities"].values():
        assert cap["state"] in {"ok", "unavailable"}
        assert cap["evidence"]
        assert datetime.fromisoformat(cap["checked_at"]).tzinfo is not None


def test_health_labels_successful_capability_checks(monkeypatch):
    # The local database SELECT 1 and FFmpeg lookup are real checks. The
    # warehouse is deliberately a synthetic connected fixture, not Oracle.
    monkeypatch.setattr(main, "media_warehouse_status", lambda: {
        "configured": True, "connected": True, "tables_found": ["media_files"],
    })
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    _assert_capability_report(data)
    assert data["status"] == "ok"
    assert {k: cap["state"] for k, cap in data["capabilities"].items()} == {
        "database": "ok", "ffmpeg": "ok", "media_warehouse": "ok",
    }
    assert data["capabilities"]["database"]["evidence"] == "SELECT 1 succeeded"
    assert data["capabilities"]["ffmpeg"]["evidence"] == "ffmpeg binary found"


@pytest.mark.parametrize("failed_capability", ["database", "ffmpeg", "media_warehouse"])
def test_health_degrades_on_failed_required_capability(monkeypatch, failed_capability):
    monkeypatch.setattr(main, "media_warehouse_status", lambda: {
        "configured": True, "connected": failed_capability != "media_warehouse",
        "tables_found": [] if failed_capability == "media_warehouse" else ["media_files"],
    })
    if failed_capability == "database":
        def failed_connect():
            raise RuntimeError("test database connection unavailable")
        monkeypatch.setattr(main.engine, "connect", failed_connect)
    if failed_capability == "ffmpeg":
        monkeypatch.setattr(main.settings, "ffmpeg_bin", "/nonexistent/vyralx-test-ffmpeg")

    response = client.get("/health")
    # HTTP liveness remains reachable; the body must not claim capability.
    assert response.status_code == 200
    data = response.json()
    _assert_capability_report(data)
    assert data["status"] == "degraded"
    assert data["capabilities"][failed_capability]["state"] == "unavailable"
    assert all(cap["state"] == "ok" for name, cap in data["capabilities"].items()
               if name != failed_capability)
