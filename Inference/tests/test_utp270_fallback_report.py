"""UTP-270: observed fallback report, no unavailable comparison."""

from app.providers.fallback_report import fallback_report

MANIFEST = {"config_revision": "fixture-rev-1",
            "defaults": {"alias": "fixture-alias"}}
CASES = [
    {"case_id": "fallback-ok", "route": "fixture-fallback",
     "timing_ms": 120, "available": True, "completed": True,
     "compression_metric": 0.5},
    {"case_id": "missing-completion", "route": "fixture-fallback",
     "timing_ms": None, "available": False, "completed": False,
     "compression_metric": 0.9},
]


def test_route_timing_availability_per_case():
    report = fallback_report(CASES, manifest=MANIFEST,
                             config_revision="fixture-rev-1")
    ok, missing = report["cases"]
    assert ok["route"] == "fixture-fallback"
    assert ok["timing_ms"] == 120
    assert ok["available"] is True
    assert missing["available"] is False


def test_missing_completion_yields_no_metric():
    report = fallback_report(CASES, manifest=MANIFEST,
                             config_revision="fixture-rev-1")
    missing = report["cases"][1]
    assert missing["compression_metric"] is None
    assert missing["metric_state"] == "unavailable"
    assert report["comparison_claimed"] is False


def test_defaults_verified_only_exact_revision():
    report = fallback_report(CASES, manifest=MANIFEST,
                             config_revision="fixture-rev-1")
    assert report["defaults"]["defaults_verified"] is True
    assert report["defaults"]["defaults"] == {"alias": "fixture-alias"}


def test_revision_mismatch_not_silently_accepted():
    report = fallback_report(CASES, manifest=MANIFEST,
                             config_revision="fixture-rev-2")
    assert report["defaults"]["defaults_verified"] is False
    assert report["defaults"]["defaults"] is None
