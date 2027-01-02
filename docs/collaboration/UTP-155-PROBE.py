"""UTP-155 probe: unsupported finding. Run from Sentinel/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from app.finding_verification import assess_finding
except ImportError:
    assess_finding = None
check("finding API exists", assess_finding is not None)
if assess_finding:
    complete = {"id": "f1", "evidence": "mock", "source": "fixture",
                "observed_at": "2026-12-24", "eligible": True}
    print(assess_finding(complete))
    print(assess_finding({"id": "f2"}))
    print(assess_finding({**complete, "simulated": True}))
    check("complete verified",
          assess_finding(complete)["status"] == "fixture_verified")
    check("incomplete unverified",
          assess_finding({"id": "f2"})["verified"] is False)
    check("simulated stays simulated",
          assess_finding({**complete, "simulated": True})["status"]
          == "simulated")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
