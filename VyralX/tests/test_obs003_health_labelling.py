"""A health response must label only the evidence it actually collected.

The original OBS-003 route reported process liveness. The current VyralX
route independently checks database, FFmpeg and media-warehouse readiness,
so its evidence class is a capability report rather than a liveness-only
answer. This is still not user workflow acceptance.
"""
from datetime import datetime
from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)


def test_health_labels_actual_capability_report():
    data = client.get("/health").json()
    assert data["status"] == "ok"
    assert data["service"] == "vyralx"
    assert data["evidence_class"] == "capability_report"
    assert datetime.fromisoformat(data["observed_at"]).tzinfo is not None
    capabilities = data["capabilities"]
    assert set(capabilities) == {"database", "ffmpeg", "media_warehouse"}
    for proof in capabilities.values():
        assert proof["state"] == "ok" and proof["evidence"]
        assert datetime.fromisoformat(proof["checked_at"]).tzinfo is not None


def test_health_degrades_when_a_dependency_check_fails(monkeypatch):
    def unavailable():
        raise ConnectionError("synthetic unavailable database")

    monkeypatch.setattr(main.engine, "connect", unavailable)
    monkeypatch.setattr(main.shutil, "which", lambda _: "/usr/bin/ffmpeg")
    monkeypatch.setattr(main, "media_warehouse_status", lambda: {"configured": False})
    data = client.get("/health").json()
    assert data["status"] == "degraded"
    assert data["evidence_class"] == "capability_report"
    assert data["capabilities"]["database"]["state"] == "unavailable"
    assert data["capabilities"]["ffmpeg"]["state"] == "ok"
    assert data["capabilities"]["media_warehouse"]["state"] == "ok"
