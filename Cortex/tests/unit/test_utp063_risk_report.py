"""UTP-063: truthful risk report on a fresh service."""
from cortex_api.risk_assessment_framework import (
    RiskAssessmentFramework,
    truthful_risk_report,
)


def test_empty_no_data_then_seeded_exact():
    fw = RiskAssessmentFramework()
    empty = fw.get_report()
    assert empty["data_status"] == "no_data"
    assert empty["total_risks"] == 0 and empty["top_risks"] == []
    assert empty["trend"] == "stable"
    fw.identify_risk(name="fixture-risk", description="seeded", category="ops",
                     likelihood=0.5, impact=100.0, owner="fixture")
    seeded = fw.get_report()
    assert seeded["data_status"] == "ok"
    assert seeded["total_risks"] == 1 and seeded["medium_risks"] == 1
    assert [r["name"] for r in seeded["top_risks"]] == ["fixture-risk"]


def test_store_unavailable_typed_degraded():
    def boom():
        raise ConnectionError("store down")
    degraded = truthful_risk_report(boom)
    assert degraded["data_status"] == "degraded"
    assert degraded["complete"] is False
    assert degraded["total_risks"] is None
    assert degraded["top_risks"] == []
