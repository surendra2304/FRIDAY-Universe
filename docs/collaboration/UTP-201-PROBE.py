"""UTP-201 probe: clock health. Run from Forge/."""
import json
import sys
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
    probe = ClockHealth(stall_threshold_ms=50)
    check("first unknown not zero",
          probe.status(process_alive=True)["last_valid_lag_ms"] is None)
    probe.record(200)
    probe.record(float("nan"))
    status = probe.status(process_alive=True)
    print(status)
    check("stall survives invalid", status["loop_state"] == "stalled"
          and status["last_valid_lag_ms"] == 200)
    check("strict JSON", json.loads(
        probe.status_json(process_alive=True))["loop_state"] == "stalled")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
