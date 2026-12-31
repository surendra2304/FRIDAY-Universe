"""UTP-182 probe: loop responsiveness. Run from Forge/."""
import json
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.loop_responsiveness import MAX_SAMPLES, LoopResponsiveness
except ImportError:
    LoopResponsiveness = None
check("responsiveness API exists", LoopResponsiveness is not None)
if LoopResponsiveness:
    p = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i, lag in enumerate([10, 20, 200, 210]):
        p.record(at_s=i, lag_ms=lag)
    status = p.status(now_s=4, process_alive=True, dependency_state="ok")
    print(status)
    check("alive but degraded", status["process_alive"]
          and status["responsiveness"] == "degraded")
    check("samples reported", status["sample_count"] == 4
          and status["p95_ms"] == 210)
    empty = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    check("no samples not healthy",
          empty.status(now_s=0, process_alive=True,
                       dependency_state="ok")["responsiveness"]
          == "unknown_no_samples")
    # Verdict 6507087178 regressions.
    aged = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i in range(10):
        aged.record(at_s=i, lag_ms=200)
    for i in range(10, 100):
        aged.record(at_s=i, lag_ms=1)
    out = aged.status(now_s=99, process_alive=True,
                      dependency_state="ok")
    check("old bad samples age out", out["responsiveness"] == "healthy"
          and out["p95_ms"] == 1)
    capped = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    for i in range(MAX_SAMPLES + 100):
        capped.record(at_s=i, lag_ms=1)
    check("retention capped", len(capped._samples) == MAX_SAMPLES)
    future = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    future.record(at_s=1000, lag_ms=5)
    future.record(at_s=9, lag_ms=5)
    check("future sample does not poison",
          future.status(now_s=10, process_alive=True,
                        dependency_state="ok")["responsiveness"]
          == "healthy")
    dep = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    dep.record(at_s=9, lag_ms=5)
    out = dep.status(now_s=10, process_alive=True,
                     dependency_state="\ud800")
    check("dependency validated, JSON-safe",
          out["dependency_state"] == "unknown"
          and json.dumps(out) is not None)
    dup = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    dup.record(at_s=10, lag_ms=200)
    dup.record(at_s=10, lag_ms=1)
    check("duplicate timestamp last is latest recorded",
          dup.status(now_s=10, process_alive=True,
                     dependency_state="ok")["last_ms"] == 1)
    huge = LoopResponsiveness(threshold_ms=1e308, stale_after_s=10)
    huge.record(at_s=9, lag_ms=5)
    check("unbounded threshold refused",
          huge.status(now_s=10, process_alive=True,
                      dependency_state="ok")["responsiveness"]
          == "unknown_invalid")
    from decimal import Decimal
    dec = LoopResponsiveness(threshold_ms=Decimal(50), stale_after_s=10)
    check("Decimal accepted", dec.record(at_s=9, lag_ms=Decimal(5))
          and dec.status(now_s=10, process_alive=True,
                         dependency_state="ok")["responsiveness"]
          == "healthy")
    class EvilFloat(float):
        def __float__(self):
            raise RuntimeError("secret-evil")
    evil = LoopResponsiveness(threshold_ms=50, stale_after_s=10)
    check("hostile subclass refused quietly",
          evil.record(at_s=9, lag_ms=EvilFloat(5)) is False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
