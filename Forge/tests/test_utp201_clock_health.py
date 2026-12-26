"""UTP-201: unhealthy clock vs idle loop (fix of PR #4814 residuals)."""
import json
import os
import sys
from decimal import Decimal
from fractions import Fraction

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.clock_health import MAX_LAG_MS, ClockHealth


def test_first_status_unknown_not_zero_and_not_healthy():
    status = ClockHealth(stall_threshold_ms=50).status(
        process_alive=True, now_ms=1_000
    )
    assert status["loop_state"] == "unknown"
    assert status["last_valid_lag_ms"] is None
    assert status["clock_healthy"] is False
    assert status["sample_age_ms"] is None
    assert status["stale"] is True


def test_invalid_only_unknown():
    probe = ClockHealth(stall_threshold_ms=50)
    for bad in [float("nan"), float("inf"), -5, "soon", None, True]:
        probe.record(bad, sampled_at_ms=1_000)
    status = probe.status(process_alive=True, now_ms=1_000)
    assert status["loop_state"] == "unknown"
    assert status["last_valid_lag_ms"] is None
    assert status["invalid_count"] == 6
    assert status["clock_healthy"] is False


def test_valid_stall_survives_invalid():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(200, sampled_at_ms=1_000)
    probe.record(float("nan"), sampled_at_ms=1_100)
    status = probe.status(process_alive=True, now_ms=1_100)
    assert status["loop_state"] == "stalled"
    assert status["last_valid_lag_ms"] == 200
    # Latest sample was invalid, so current clock data is unhealthy
    # even though the last valid stall remains visible.
    assert status["clock_healthy"] is False


def test_clock_healthy_recovers_after_invalid():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(float("inf"), sampled_at_ms=1_000)
    assert probe.status(now_ms=1_000)["clock_healthy"] is False
    recovered = probe.record(5, sampled_at_ms=1_100)
    assert recovered["loop_state"] == "idle"
    assert recovered["clock_healthy"] is True
    # Cumulative invalid_count does not pin health down forever.
    assert recovered["invalid_count"] == 1
    probe.record(float("nan"), sampled_at_ms=1_200)
    assert probe.status(now_ms=1_200)["clock_healthy"] is False
    again = probe.record(200, sampled_at_ms=1_300)
    assert again["loop_state"] == "stalled"
    assert again["clock_healthy"] is True


def test_recovered_and_strict_json_liveness():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(float("inf"), sampled_at_ms=1_000)
    probe.record(5, sampled_at_ms=1_100)
    payload = json.loads(probe.status_json(process_alive=False, now_ms=1_100))
    assert payload["loop_state"] == "idle"
    assert payload["process_alive"] is False
    assert payload["clock_healthy"] is True


def test_record_liveness_is_stored_not_assumed():
    probe = ClockHealth(stall_threshold_ms=50)
    assert probe.status(now_ms=1_000)["process_alive"] is False
    recorded = probe.record(5, process_alive=False, sampled_at_ms=1_000)
    assert recorded["process_alive"] is False
    assert probe.status(now_ms=1_000)["process_alive"] is False
    # Explicit status override applies to that call only.
    assert probe.status(process_alive=True, now_ms=1_000)["process_alive"] is True
    assert probe.status(now_ms=1_000)["process_alive"] is False
    probe.record(5, process_alive=True, sampled_at_ms=1_100)
    assert probe.status(now_ms=1_100)["process_alive"] is True


def test_process_alive_bool_only_and_state_unchanged_on_raise():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(5, sampled_at_ms=1_000)
    for bad in [1, "false", None]:
        with pytest.raises(ValueError):
            probe.record(5, process_alive=bad, sampled_at_ms=1_100)
        with pytest.raises(ValueError):
            probe.status(process_alive=bad, now_ms=1_100)
    status = probe.status(now_ms=1_100)
    assert status["invalid_count"] == 0
    assert status["last_valid_lag_ms"] == 5
    assert status["sample_age_ms"] == 100


def test_threshold_positive_bounded_typed():
    for bad in [
        0,
        -1,
        float("nan"),
        float("inf"),
        True,
        "50",
        None,
        1e308,
        10**400,
        Decimal("NaN"),
        MAX_LAG_MS + 1,
    ]:
        with pytest.raises(ValueError):
            ClockHealth(stall_threshold_ms=bad)
    assert ClockHealth(stall_threshold_ms=MAX_LAG_MS).stall_threshold_ms == MAX_LAG_MS


def test_max_sample_age_positive_bounded_typed():
    for bad in [0, -1, float("inf"), True, "soon", 1e308]:
        with pytest.raises(ValueError):
            ClockHealth(stall_threshold_ms=50, max_sample_age_ms=bad)


def test_lag_bounded_and_typed_invalid():
    probe = ClockHealth(stall_threshold_ms=50)
    bad_values = [
        1e308,
        MAX_LAG_MS + 1,
        10**400,
        True,
        "5",
        None,
        [5],
        {"lag": 5},
        5j,
        float("-inf"),
        Decimal("Infinity"),
    ]
    for bad in bad_values:
        probe.record(bad, sampled_at_ms=1_000)
    status = probe.status(now_ms=1_000)
    assert status["invalid_count"] == len(bad_values)
    assert status["loop_state"] == "unknown"
    at_bound = probe.record(MAX_LAG_MS, sampled_at_ms=1_100)
    assert at_bound["loop_state"] == "stalled"
    assert at_bound["clock_healthy"] is True


def test_decimal_and_fraction_accepted():
    probe = ClockHealth(
        stall_threshold_ms=Decimal("50"), max_sample_age_ms=Fraction(30_000, 1)
    )
    assert probe.stall_threshold_ms == 50
    assert probe.record(Decimal("5.5"), sampled_at_ms=1_000)["loop_state"] == "idle"
    status = probe.record(Fraction(200, 1), sampled_at_ms=1_100)
    assert status["loop_state"] == "stalled"
    assert status["last_valid_lag_ms"] == 200
    assert status["invalid_count"] == 0


def test_threshold_boundary():
    probe = ClockHealth(stall_threshold_ms=50)
    assert probe.record(50, sampled_at_ms=1_000)["loop_state"] == "idle"
    assert probe.record(50.001, sampled_at_ms=1_100)["loop_state"] == "stalled"


def test_private_state_not_forgeable():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(200, sampled_at_ms=1_000)
    for attr, value in [
        ("_last_valid_ms", 0),
        ("_invalid_count", -1),
        ("stall_threshold_ms", 10**9),
        ("max_sample_age_ms", 10**9),
        ("forged", True),
    ]:
        with pytest.raises(AttributeError):
            setattr(probe, attr, value)
    status = probe.status(now_ms=1_000)
    assert status["loop_state"] == "stalled"
    assert status["invalid_count"] == 0
    assert json.loads(probe.status_json(now_ms=1_000))["loop_state"] == "stalled"


def test_stale_valid_reading_ages_out_and_recovers():
    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    probe.record(200, sampled_at_ms=1_000)
    fresh = probe.status(now_ms=2_000)
    assert fresh["loop_state"] == "stalled"
    assert fresh["stale"] is False
    assert fresh["sample_age_ms"] == 1_000
    assert fresh["clock_healthy"] is True
    stale = probe.status(now_ms=2_001)
    assert stale["loop_state"] == "unknown"
    assert stale["stale"] is True
    assert stale["sample_age_ms"] == 1_001
    assert stale["last_valid_lag_ms"] == 200
    assert stale["clock_healthy"] is False
    recovered = probe.record(5, sampled_at_ms=3_000)
    assert recovered["loop_state"] == "idle"
    assert recovered["clock_healthy"] is True
    assert recovered["stale"] is False


def test_invalid_sample_does_not_refresh_valid_age():
    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    probe.record(200, sampled_at_ms=1_000)
    probe.record(float("nan"), sampled_at_ms=1_900)
    status = probe.status(now_ms=2_001)
    # Latest sample is fresh but invalid; the valid stall has aged out.
    assert status["sample_age_ms"] == 101
    assert status["stale"] is False
    assert status["loop_state"] == "unknown"
    assert status["clock_healthy"] is False


def test_timestamp_validation_typed_and_state_unchanged():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(5, sampled_at_ms=1_000)
    for bad in [-1, float("nan"), float("inf"), True, "now", 10**400]:
        with pytest.raises(ValueError):
            probe.record(5, sampled_at_ms=bad)
        with pytest.raises(ValueError):
            probe.status(now_ms=bad)
    status = probe.status(now_ms=1_100)
    assert status["invalid_count"] == 0
    assert status["sample_age_ms"] == 100


def test_status_dict_not_aliased():
    probe = ClockHealth(stall_threshold_ms=50)
    probe.record(5, sampled_at_ms=1_000)
    status = probe.status(now_ms=1_000)
    status["loop_state"] = "stalled"
    status["invalid_count"] = 99
    fresh = probe.status(now_ms=1_000)
    assert fresh["loop_state"] == "idle"
    assert fresh["invalid_count"] == 0


def test_out_of_order_older_sample_does_not_overwrite_newer():
    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    probe.record(200, process_alive=True, sampled_at_ms=2_000)
    older = probe.record(5, process_alive=False, sampled_at_ms=1_000)
    assert older["loop_state"] == "stalled"
    assert older["last_valid_lag_ms"] == 200
    assert older["process_alive"] is True
    assert older["invalid_count"] == 1
    assert older["clock_healthy"] is True
    status = probe.status(now_ms=2_000)
    assert status["loop_state"] == "stalled"
    assert status["sample_age_ms"] == 0


def test_future_dated_sample_not_fresh_or_healthy():
    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    probe.record(5, sampled_at_ms=5_000)
    status = probe.status(now_ms=4_000)
    assert status["sample_age_ms"] == -1_000
    assert status["stale"] is True
    assert status["clock_healthy"] is False
    assert status["loop_state"] == "unknown"
    fresh = probe.status(now_ms=5_000)
    assert fresh["sample_age_ms"] == 0
    assert fresh["stale"] is False
    assert fresh["clock_healthy"] is True
    assert fresh["loop_state"] == "idle"


def test_hostile_numeric_subclasses_refused_without_crash():
    class EvilFloat(float):
        def __float__(self):
            raise RuntimeError("evil-secret")

    class EvilInt(int):
        def __float__(self):
            raise RuntimeError("evil-secret")

    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    for bad in (EvilFloat(5), EvilInt(5)):
        status = probe.record(bad, sampled_at_ms=1_000)
        assert status["loop_state"] == "unknown"
    assert probe.status(now_ms=1_000)["invalid_count"] == 2
    try:
        ClockHealth(stall_threshold_ms=EvilFloat(50))
        raise AssertionError("hostile threshold must raise")
    except ValueError as exc:
        assert "evil-secret" not in str(exc)
    try:
        probe.record(5, sampled_at_ms=EvilFloat(1_000))
        raise AssertionError("hostile timestamp must raise")
    except ValueError as exc:
        assert "evil-secret" not in str(exc)
