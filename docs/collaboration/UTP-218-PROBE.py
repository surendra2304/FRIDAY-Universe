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
    check("kinds distinguished", len(result["items"]) == 3)
    check("zero settings written", result["settings_written"] == 0)
    alias = posture_report([
        {"kind": "observed_concern", "fixture_id": "fixture-lock"},
        {"kind": "observed_concern", "fixture_id": " fixture-lock "},
    ], known_fixture_ids={"fixture-lock", " fixture-lock "})
    check("padded alias collapses", len(alias["items"]) == 1)
    for name, fn in [
        ("surrogate id refused", lambda: posture_report(
            [{"kind": "observed_concern", "fixture_id": "\ud800"}],
            known_fixture_ids={"\ud800"})),
        ("oversized detail refused", lambda: posture_report(
            [{"kind": "observed_concern", "fixture_id": "fixture-lock",
              "detail": "x" * 2001}], known_fixture_ids={"fixture-lock"})),
        ("items None typed", lambda: posture_report(
            None, known_fixture_ids={"fixture-lock"})),
    ]:
        try:
            fn()
        except (TypeError, ValueError):
            check(name, True)
        else:
            check(name, False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
