"""UTP-123 probe: measured target. Run from Futuris/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from futuris.services.measured_target import MeasuredTargetRegistry
except ImportError:
    MeasuredTargetRegistry = None
check("measured target API exists", MeasuredTargetRegistry is not None)
if MeasuredTargetRegistry:
    reg = MeasuredTargetRegistry()
    ok = reg.register(target_id="t1", source="fixture-feed", cadence="daily",
                      units="count/day", coverage="2026-12-01..2026-12-07",
                      observations=[3, 4, 5])
    bad = reg.register(target_id="bad", cadence="daily", units="x",
                       coverage="y", observations=[1])
    print(ok); print(bad)
    check("valid preserves provenance", ok["measured"] is True
          and ok["source"] == "fixture-feed" and ok["units"] == "count/day")
    check("incomplete rejected not measured",
          bad["measured"] is False and bad["missing"] == ["source"])
    check("unavailable not generated",
          reg.request("missing")["observations"] == [])
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
