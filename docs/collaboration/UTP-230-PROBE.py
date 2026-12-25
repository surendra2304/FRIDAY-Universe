"""UTP-230 probe: partial-evidence report. Run from Forge/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.selfrepair.partial_evidence_report import build_report
except ImportError:
    build_report = None

check("partial evidence report API exists", build_report is not None)
if build_report:
    baseline = {"entry_id": "fixture-baseline", "kind": "baseline",
                "revision": "rev-base", "observed": "target failing"}
    test_only = {"entry_id": "fixture-test-fix", "kind": "test_only",
                 "revision": "rev-test", "observed": "tests repaired"}
    change = {"entry_id": "fixture-change", "kind": "behavior_change",
              "before_revision": "rev-base", "after_revision": "rev-fixed",
              "input": "fixture-input", "before_observed": "wrong",
              "after_observed": "right", "deployed": False}
    report = build_report([baseline, test_only, change])
    partial = build_report([{**baseline, "observed": None}, None, change])
    print(report)
    check("baseline/test-only labelled, not deployed progress",
          report["entries"][0]["label"] == "baseline_diagnostic"
          and report["entries"][1]["label"] == "test_maintenance_only"
          and report["deployed_progress_count"] == 0)
    check("behavior change links exact revisions/input",
          report["entries"][2]["before_revision"] == "rev-base"
          and report["entries"][2]["after_revision"] == "rev-fixed"
          and report["entries"][2]["input"] == "fixture-input")
    check("missing evidence and unavailable contributor stay unknown",
          partial["unknown_count"] == 2
          and partial["deployed_progress_count"] == 0)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
