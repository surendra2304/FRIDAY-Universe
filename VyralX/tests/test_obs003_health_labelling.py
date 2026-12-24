"""TASK-OBS-003 — VyralX health labels measured capabilities.

REL-004 now exposes the database, FFmpeg and media warehouse checks as
a capability report. A responding process is not proof that these checks
passed; /ready separately fails closed when a required dependency is down.
"""

from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def _patch_health(monkeypatch, unavailable=None):
    @contextmanager
    def connect():
        if unavailable == "database":
            raise RuntimeError("fixture database unavailable")
        yield SimpleNamespace(execute=lambda _statement: None)

    monkeypatch.setattr(main, "engine", SimpleNamespace(connect=connect))
    monkeypatch.setattr(main.shutil, "which", lambda _bin: None if unavailable == "ffmpeg" else "/fixture/ffmpeg")
    monkeypatch.setattr(main, "media_warehouse_status", lambda: {
        "configured": True,
        "connected": unavailable != "media_warehouse",
        "tables_found": ["fixture_table"] if unavailable != "media_warehouse" else [],
    })


def test_health_labels_process_liveness(monkeypatch):
    _patch_health(monkeypatch)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "vyralx"
    assert data["evidence_class"] == "capability_report"
    assert data["observed_at"]
    assert set(data["capabilities"]) == {"database", "ffmpeg", "media_warehouse"}
    for capability in data["capabilities"].values():
        assert capability["state"] == "ok"
        assert capability["evidence"]
        assert capability["checked_at"]


@pytest.mark.parametrize("unavailable", ["database", "ffmpeg", "media_warehouse"])
def test_dependency_failure_is_not_reported_as_healthy(monkeypatch, unavailable):
    _patch_health(monkeypatch, unavailable)
    monkeypatch.setattr(main.settings, "worker_required", False)
    response = client.get("/health")
    assert response.status_code == 200  # process answers, dependency does not
    data = response.json()
    assert data["status"] == "degraded"
    assert data["evidence_class"] == "capability_report"
    assert data["capabilities"][unavailable]["state"] == "unavailable"
    assert data["capabilities"][unavailable]["evidence"]
    assert data["capabilities"][unavailable]["checked_at"]
    for name, capability in data["capabilities"].items():
        if name != unavailable:
            assert capability["state"] == "ok"

    readiness = client.get("/ready")
    assert readiness.status_code == 503
    assert readiness.json()["status"] == "degraded"
