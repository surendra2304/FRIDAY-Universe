"""UTP-201 probe: clock health. Run from Forge/."""
import json
import sys
from decimal import Decimal

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from forge.clock_health import ClockHealth
except ImportError:
    ClockHealth = None
check("clock health API exists", ClockHealth is not None)
if ClockHealth:
    probe = ClockHealth(stall_threshold_ms=50, max_sample_age_ms=1_000)
    first = probe.status(process_alive=True, now_ms=1_000)
    check("first unknown not zero and not healthy",
          first["loop_state"] == "unknown"
          and first["last_valid_lag_ms"] is None
          and first["clock_healthy"] is False)
    probe.record(200, sampled_at_ms=1_000)
    probe.record(float("nan"), sampled_at_ms=1_100)
    status = probe.status(process_alive=True, now_ms=1_100)
    print(status)
    check("stall survives invalid, health reflects latest sample",
          status["loop_state"] == "stalled"
          and status["last_valid_lag_ms"] == 200
          and status["clock_healthy"] is False)
    recovered = probe.record(Decimal("5"), sampled_at_ms=1_200)
    check("clock_healthy recovers on valid sample (Decimal accepted)",
          recovered["loop_state"] == "idle"
          and recovered["clock_healthy"] is True)
    stale = probe.status(now_ms=2_201)
    check("stale reading ages out to unknown",
          stale["loop_state"] == "unknown"
          and stale["stale"] is True
          and stale["clock_healthy"] is False)
    dead = ClockHealth(stall_threshold_ms=50)
    check("recorded liveness not assumed alive",
          dead.record(5, process_alive=False,
                      sampled_at_ms=1_000)["process_alive"] is False)
    try:
        ClockHealth(stall_threshold_ms=0)
        bounded = False
    except ValueError:
        bounded = True
    check("zero threshold rejected", bounded)
    check("unbounded lag counted invalid",
          ClockHealth(stall_threshold_ms=50).record(
              1e308, sampled_at_ms=1_000)["invalid_count"] == 1)
    forged = ClockHealth(stall_threshold_ms=50)
    try:
        forged._last_valid_ms = 0
        private = False
    except AttributeError:
        private = True
    check("state not forgeable", private)
    check("strict JSON", json.loads(
        probe.status_json(now_ms=1_200))["loop_state"] == "idle")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
