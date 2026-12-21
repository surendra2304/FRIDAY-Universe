"""Verify VyralX reports dependency evidence separately from process liveness."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.parametrize("available", [True, False])
def test_health_reports_missing_encoder(monkeypatch, available):
    monkeypatch.setattr("app.main.shutil.which", lambda _: "/fixture/ffmpeg" if available else None)
    monkeypatch.setattr("app.main.media_warehouse_status", lambda: {"configured": False})
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == ("ok" if available else "degraded")
    assert data["service"] == "vyralx"
    assert data["evidence_class"] == "capability_report"
    assert data["observed_at"]
    caps = data["capabilities"]
    assert caps["database"]["state"] == "ok"
    assert caps["media_warehouse"]["state"] == "ok"
    assert caps["ffmpeg"]["state"] == ("ok" if available else "unavailable")
    assert caps["ffmpeg"]["checked_at"]
