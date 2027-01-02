"""UTP-182: loop responsiveness separate from process health."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.loop_responsiveness import LoopResponsiveness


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
    from forge.loop_responsiveness import LoopResponsiveness
    r=LoopResponsiveness(threshold_ms=10,stale_after_s=10); r.record(at_s=1,lag_ms=1)
    assert r.status(now_s=2,process_alive="false",dependency_state="ok")["process_alive"] is False


def test_m16_out_of_order_last_by_timestamp():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=100, lag_ms=5)
    probe.record(at_s=90, lag_ms=5)
    status = probe.status(now_s=101, process_alive=True, dependency_state="ok")
    assert status["responsiveness"] == "healthy"
    assert status["last_ms"] == 5 and status["stale"] is False


def test_m16_stale_never_healthy():
    probe = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    probe.record(at_s=0, lag_ms=5)
    assert probe.status(now_s=100, process_alive=True,
                        dependency_state="ok")["responsiveness"] != "healthy"
