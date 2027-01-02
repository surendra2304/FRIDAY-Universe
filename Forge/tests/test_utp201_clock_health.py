"""UTP-201: unhealthy clock vs idle loop."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.clock_health import ClockHealth


def test_first_status_unknown_not_zero():
    status = ClockHealth(stall_threshold_ms=50).status(process_alive=True)
    assert status["loop_state"] == "unknown"
    assert status["last_valid_lag_ms"] is None


def test_invalid_only_unknown():
    probe = ClockHealth(stall_threshold_ms=50)
    for bad in [float("nan"), float("inf"), -5, "soon", None, True]:
        probe.record(bad)
    status = probe.status(process_alive=True)
    assert status["loop_state"] == "unknown"
    assert status["last_valid_lag_ms"] is None
    assert status["invalid_count"] == 6
    assert status["clock_healthy"] is False


def test_valid_stall_survives_invalid():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(200)
    probe.record(float("nan"))
    status = probe.status(process_alive=True)
    assert status["loop_state"] == "stalled"
    assert status["last_valid_lag_ms"] == 200


def test_recovered_and_strict_json_liveness():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(float("inf"))
    probe.record(5)
    payload = json.loads(probe.status_json(process_alive=False))
    assert payload["loop_state"] == "idle"
    assert payload["process_alive"] is False


def test_m16_invalid_never_idle():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(float("nan"))
    assert probe.status(process_alive=True)["loop_state"] == "unknown"


def test_m16_huge_threshold_and_lag_typed():
    import pytest
    with pytest.raises(ValueError):
        ClockHealth(stall_threshold_ms=10**400)
    assert ClockHealth(stall_threshold_ms=100).record(10**400)["invalid_count"] == 1


def test_m16_process_alive_bool_only():
    import pytest
    with pytest.raises(ValueError):
        ClockHealth(stall_threshold_ms=1).status(process_alive="false")
