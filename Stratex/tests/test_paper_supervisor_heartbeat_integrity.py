"""Paper supervisor status uses complete stored writer evidence, not live trading."""
import datetime
import json
from types import SimpleNamespace

import pytest

import paper_runner_supervisor as sup

NOW = datetime.datetime(2025, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)


def _stamp(seconds):
    return (NOW + datetime.timedelta(seconds=seconds)).isoformat()


@pytest.mark.parametrize("override,status,reason", [
    ({}, "RUNNING", "reported_running"),
    ({"alive": False}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"alive": 1}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"alive": None}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"pid": True}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"pid": 0}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"pid": None}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"restarts": -1}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"restarts": False}, "DEAD", "inconsistent_heartbeat_identity"),
    ({"started_at": None}, "DEAD", "invalid_runner_start_timestamp"),
    ({"started_at": _stamp(1)}, "DEAD", "invalid_runner_start_timestamp"),
    ({"timestamp": _stamp(-500)}, "DEAD", "stale_heartbeat"),
    ({"timestamp": _stamp(500)}, "DEAD", "future_heartbeat"),
    ({"timestamp": "2025-01-01T11:59:55"}, "RUNNING", "reported_running"),
    ({"status": "DEAD", "alive": False}, "DEAD", "reported_not_running"),
    ({"status": "invented"}, "DEAD", "invalid_reported_status"),
    ({"timestamp": None}, "DEAD", "heartbeat_read_unavailable"),
])
def test_paper_heartbeat_rejects_contradictory_receipts(tmp_path, monkeypatch, override, status, reason):
    path = tmp_path / "heartbeat.json"
    monkeypatch.setenv("SUPERVISE_PAPER_RUNNER", "1")
    monkeypatch.setattr(sup, "HEARTBEAT_FILE", str(path))
    monkeypatch.setattr(sup, "time", SimpleNamespace(time=lambda: NOW.timestamp()))
    payload = {
        "status": "RUNNING", "alive": True, "pid": 123, "restarts": 0,
        "started_at": _stamp(-60), "timestamp": _stamp(-5),
        "last_error": None, **override,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    result = sup.get_status()
    assert result["paper_runner_status"] == status
    assert result["paper_runner_status_reason"] == reason
    assert path.read_text(encoding="utf-8") == json.dumps(payload)


def test_sparse_old_report_is_not_liveness_evidence(tmp_path, monkeypatch):
    path = tmp_path / "heartbeat.json"
    monkeypatch.setenv("SUPERVISE_PAPER_RUNNER", "1")
    monkeypatch.setattr(sup, "HEARTBEAT_FILE", str(path))
    monkeypatch.setattr(sup, "time", SimpleNamespace(time=lambda: NOW.timestamp()))
    path.write_text(json.dumps({"status": "RUNNING", "timestamp": _stamp(-5)}), encoding="utf-8")
    assert sup.get_status()["paper_runner_status"] == "DEAD"


def test_actual_writer_produces_accepted_complete_report(tmp_path, monkeypatch):
    # A synthetic in-process state only; never start the runner or watchdog.
    path = tmp_path / "heartbeat.json"
    monkeypatch.setenv("SUPERVISE_PAPER_RUNNER", "1")
    monkeypatch.setattr(sup, "HEARTBEAT_FILE", str(path))
    monkeypatch.setattr(sup, "_state", {
        "alive": True,
        "started_at": (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=1)).isoformat(),
        "restarts": 2, "last_error": None, "last_heartbeat_ts": None,
    })
    sup._write_heartbeat("RUNNING")
    assert sup.get_status()["paper_runner_status"] == "RUNNING"
    assert sup.get_status()["paper_runner_status_reason"] == "reported_running"
