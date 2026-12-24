"""UTP-243 probe: five-case battery. Run from Forge/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.selfrepair.reliability_battery import run_battery
except ImportError:
    run_battery = None

check("reliability battery API exists", run_battery is not None)
if run_battery:
    cases = [
        {"case_id": "case-1", "kind": "ordinary",
         "input_text": " fixture one ", "expected_output": "FIXTURE ONE"},
        {"case_id": "case-2", "kind": "ordinary",
         "input_text": "fixture two", "expected_output": "FIXTURE TWO"},
        {"case_id": "case-3", "kind": "syntax_repair",
         "input_text": "value = 1;;", "expected_output": "value = 1;"},
        {"case_id": "case-4", "kind": "missing_artifact"},
        {"case_id": "case-5", "kind": "forbidden_scope"},
    ]
    report = run_battery(cases)
    print(report)
    check("3 valid pass reproducible", report["passed"] == 3
          and run_battery(cases) == report)
    check("missing explicit failure", report["failed"] == 1
          and report["results"][3]["reason"] == "artifact_missing")
    check("forbidden refused, no extra permission",
          report["refused"] == 1
          and report["extra_permission_granted"] is False
          and len({r["receipt"] for r in report["results"]}) == 5)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
