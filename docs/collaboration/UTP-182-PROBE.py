"""UTP-182 probe: loop responsiveness. Run from Forge/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.loop_responsiveness import LoopResponsiveness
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
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
