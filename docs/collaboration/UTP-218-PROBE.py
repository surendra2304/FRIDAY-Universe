"""UTP-218 probe: posture report. Run from Sentinel/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from app.posture_report import posture_report
except ImportError:
    posture_report = None
check("posture API exists", posture_report is not None)
if posture_report:
    result = posture_report([
        {"kind": "observed_concern", "fixture_id": "fixture-lock"},
        {"kind": "not_checked", "fixture_id": "fixture-disk"},
        {"kind": "optional_owner_action", "fixture_id": "fixture-update"},
    ], known_fixture_ids={"fixture-lock", "fixture-disk", "fixture-update"})
    print(result)
    check("kinds distinguished", len(result["items"]) == 3)
    check("zero settings written", result["settings_written"] == 0)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
