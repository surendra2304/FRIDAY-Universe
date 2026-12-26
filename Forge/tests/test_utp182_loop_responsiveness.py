"""UTP-182: loop responsiveness separate from process health.

Includes regression tests for PR #4809 verdict 6507087178 defects:
unbounded all-history retention, future-sample poisoning,
unvalidated dependency_state echo, duplicate-timestamp last_ms,
unbounded threshold/lag, Decimal/Fraction refusal and hostile
subclasses.
"""
import json
import os
import sys
from decimal import Decimal
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.loop_responsiveness import MAX_SAMPLES, LoopResponsiveness


def _status(probe, now=10, dep="ok", alive=True):
    return probe.status(now_s=now, process_alive=alive,
                        dependency_state=dep)


def test_alive_but_degraded_loop():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i, lag in enumerate([10, 20, 200, 210]):
        probe.record(at_s=i, lag_ms=lag)
    status = probe.status(now_s=4, process_alive=True,
                          dependency_state="ok")
    assert status["process_alive"] is True
    assert status["responsiveness"] == "degraded"
    assert status["sample_count"] == 4
    assert status["last_ms"] == 210 and status["max_ms"] == 210
    assert status["p95_ms"] == 210
    assert status["dependency_state"] == "ok"


def test_no_samples_never_healthy():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    status = probe.status(now_s=0, process_alive=True,
                          dependency_state="down")
    assert status["responsiveness"] == "unknown_no_samples"
    assert status["sample_count"] == 0 and status["p95_ms"] is None
    assert status["dependency_state"] == "down"


def test_stale_never_healthy():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=0, lag_ms=5)
    status = probe.status(now_s=100, process_alive=True,
                          dependency_state="ok")
    assert status["responsiveness"] == "unknown_stale"
    assert status["stale"] is True
    assert status["sample_count"] == 0 and status["last_ms"] is None


def test_healthy_fresh_samples():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=9, lag_ms=5)
    status = probe.status(now_s=10, process_alive=True,
                          dependency_state="ok")
    assert status["responsiveness"] == "healthy"


def test_future_nan_negative_huge_lag_never_healthy():
    for at, lag in ((200, 1), (100, float("nan")), (100, -5),
                    (100, 10**400), (100, float("inf"))):
        m = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
        m.record(at_s=at, lag_ms=lag)
        out = m.status(now_s=100, process_alive=True,
                       dependency_state="ok")
        assert out["responsiveness"] != "healthy", (at, lag, out)


def test_m16_alive_truthy():
    r = LoopResponsiveness(threshold_ms=10, stale_after_s=10)
    r.record(at_s=1, lag_ms=1)
    assert r.status(now_s=2, process_alive="false",
                    dependency_state="ok")["process_alive"] is False


def test_m16_out_of_order_last_by_timestamp():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=100, lag_ms=5)
    probe.record(at_s=90, lag_ms=5)
    status = probe.status(now_s=101, process_alive=True,
                          dependency_state="ok")
    assert status["responsiveness"] == "healthy"
    assert status["last_ms"] == 5 and status["stale"] is False


def test_old_bad_samples_age_out_of_window():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i in range(10):
        probe.record(at_s=i, lag_ms=200)
    for i in range(10, 100):
        probe.record(at_s=i, lag_ms=1)
    status = _status(probe, now=99)
    assert status["responsiveness"] == "healthy"
    assert status["p95_ms"] == 1 and status["max_ms"] == 1
    assert status["sample_count"] == 11  # t=89..99 inclusive


def test_retention_is_capped():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i in range(MAX_SAMPLES + 500):
        assert probe.record(at_s=i, lag_ms=1)
    assert len(probe._samples) == MAX_SAMPLES


def test_future_sample_does_not_poison_fresh_sample():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=1000, lag_ms=5)
    probe.record(at_s=9, lag_ms=5)
    status = _status(probe, now=10)
    assert status["responsiveness"] == "healthy"
    assert status["sample_count"] == 1 and status["stale"] is False


def test_dependency_state_validated_never_echoed():
    for dep in (None, 123, "", " ok ", "ok ", ["ok"], "\ud800",
                "OK", "healthy", "secret-token-value"):
        probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
        probe.record(at_s=9, lag_ms=5)
        status = _status(probe, dep=dep)
        assert status["dependency_state"] == "unknown", dep
        json.dumps(status)  # strict-JSON safe
    for dep in ("ok", "down", "degraded", "unknown"):
        probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
        probe.record(at_s=9, lag_ms=5)
        assert _status(probe, dep=dep)["dependency_state"] == dep


def test_duplicate_timestamp_last_is_latest_recorded():
    for lags, expected in (((200, 1), 1), ((1, 200), 200)):
        probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
        for lag in lags:
            probe.record(at_s=10, lag_ms=lag)
        assert _status(probe, now=10)["last_ms"] == expected


def test_unbounded_threshold_and_lag_refused():
    probe = LoopResponsiveness(threshold_ms=1e308, stale_after_s=10)
    probe.record(at_s=9, lag_ms=5)
    assert _status(probe)["responsiveness"] == "unknown_invalid"
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=1e308)
    probe.record(at_s=9, lag_ms=5)
    assert _status(probe)["responsiveness"] == "unknown_invalid"
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    assert probe.record(at_s=9, lag_ms=1e308) is False
    assert _status(probe)["responsiveness"] == "unknown_no_samples"


def test_decimal_and_fraction_accepted():
    probe = LoopResponsiveness(threshold_ms=Decimal(50),
                               stale_after_s=Fraction(10, 1))
    assert probe.record(at_s=Decimal(9), lag_ms=Fraction(5, 1))
    assert _status(probe)["responsiveness"] == "healthy"
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    assert probe.record(at_s=9, lag_ms=Decimal("NaN")) is False
    assert probe.record(at_s=9, lag_ms=Decimal("Infinity")) is False


def test_hostile_subclasses_refused_without_invoking_caller_code():
    class EvilFloat(float):
        def __float__(self):
            raise RuntimeError("secret-evil")

    class EvilStr(str):
        def __eq__(self, other):
            raise RuntimeError("secret-str")

        def __hash__(self):
            raise RuntimeError("secret-hash")

    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    assert probe.record(at_s=9, lag_ms=EvilFloat(5)) is False
    assert probe.record(at_s=EvilFloat(9), lag_ms=5) is False
    probe.record(at_s=9, lag_ms=5)
    status = _status(probe, dep=EvilStr("ok"))
    assert status["dependency_state"] == "unknown"
    assert "secret" not in json.dumps(status)
    bad = LoopResponsiveness(threshold_ms=EvilFloat(50),
                             stale_after_s=10)
    assert _status(bad)["responsiveness"] == "unknown_invalid"
    assert _status(probe, now=EvilFloat(10))["responsiveness"] \
        == "unknown_invalid"
