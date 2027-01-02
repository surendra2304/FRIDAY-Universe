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
                     likelihood=0.5, impact=0.5, owner="fixture")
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


def test_invalid_likelihood_impact_rejected():
    import pytest
    fw = RiskAssessmentFramework()
    for likelihood, impact in [(float("nan"), 0.5), (99, 0.5), (0.5, -1), (True, 0.5)]:
        with pytest.raises(ValueError):
            fw.identify_risk(name="x", description="d", category="ops",
                             likelihood=likelihood, impact=impact)
    degraded = truthful_risk_report(lambda: (_ for _ in ()).throw(ConnectionError("secret-token")))
    assert degraded["error"] == "ConnectionError"


def test_m16_get_report_no_regenerate_and_forged():
    fw = RiskAssessmentFramework()
    fw.get_report(); n = fw.get_report()["total_reports"]
    assert fw.get_report()["total_reports"] == n
    assert truthful_risk_report(lambda: {"ok": True, "complete": True, "total_risks": 999})["data_status"] == "degraded"


def test_m16_hostile_likelihood_rejected():
    import pytest

    class Hostile(float):
        def __float__(self):
            raise RuntimeError("secret-token")

    fw = RiskAssessmentFramework()
    with pytest.raises(ValueError):
        fw.identify_risk(name="x", description="d", category="ops",
                         likelihood=Hostile(0.5), impact=0.5)


def test_m16_hostile_budget_rejected():
    import pytest

    class Hostile(float):
        def __float__(self):
            raise RuntimeError("secret-token")

    fw = RiskAssessmentFramework()
    risk = fw.identify_risk(name="x", description="d", category="ops",
                            likelihood=0.5, impact=0.5)
    with pytest.raises(ValueError):
        fw.create_treatment(risk.risk_id, "avoid", ["a"], budget=Hostile(1.0))


def test_m16_hostile_deadline_rejected():
    import pytest

    class Hostile(float):
        def __float__(self):
            raise RuntimeError("secret-token")

    fw = RiskAssessmentFramework()
    risk = fw.identify_risk(name="x", description="d", category="ops",
                            likelihood=0.5, impact=0.5)
    with pytest.raises(ValueError):
        fw.create_treatment(risk.risk_id, "avoid", ["a"], deadline=Hostile(1.0))


def test_m16_empty_never_ok():
    report = RiskAssessmentFramework().get_report()
    assert report["data_status"] == "no_data"
    assert report["total_risks"] == 0
