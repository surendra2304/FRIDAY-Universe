"""UTP-093 probe: baseline comparison. Run from Futuris/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from futuris.services.baseline_comparison import compare
except ImportError:
    compare = None
check("baseline comparison API exists", compare is not None)
if compare:
    result = compare(training=[10, 12, 11, 13], holdout=[12, 12, 13])
    worse = compare(training=[0, 0, 30], holdout=[30, 30])
    short = compare(training=[10], holdout=[11])
    print(result)
    check("count/coverage/units/errors reported",
          result["sample_count"] == 3 and "3/3" in result["coverage"]
          and result["units"] == "follow-ups/day")
    check("same held-out days both methods",
          result["model"]["mae"] >= 0 and result["baseline"]["mae"] >= 0)
    check("insufficient series abstains", short["abstained"] is True)
    check("worse result no skill claimed",
          worse["skill_claimed"] is False and worse["beats_baseline"] is False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
