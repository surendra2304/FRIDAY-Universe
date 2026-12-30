"""UTP-270 probe: fallback report. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.providers.fallback_report import fallback_report
except ImportError:
    fallback_report = None

check("fallback report API exists", fallback_report is not None)
if fallback_report:
    manifest = {"config_revision": "fixture-rev-1",
                "defaults": {"alias": "fixture-alias"}}
    cases = [
        {"case_id": "fallback-ok", "route": "fixture-fallback",
         "timing_ms": 120, "available": True, "completed": True,
         "compression_metric": 0.5},
        {"case_id": "missing-completion", "route": "fixture-fallback",
         "timing_ms": None, "available": False, "completed": False,
         "compression_metric": 0.9},
    ]
    report = fallback_report(cases, manifest=manifest,
                             config_revision="fixture-rev-1")
    mismatch = fallback_report(cases, manifest=manifest,
                               config_revision="fixture-rev-2")
    print(report)
    check("per-case route/timing observed",
          report["cases"][0]["timing_ms"] == 120)
    check("missing completion no metric",
          report["cases"][1]["compression_metric"] is None
          and report["comparison_claimed"] is False)
    check("defaults exact revision only",
          report["defaults"]["defaults_verified"] is True
          and mismatch["defaults"]["defaults_verified"] is False)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
