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


def test_same_count_swap_and_treatment_reflected():
    from cortex_api.risk_assessment_framework import Risk
    fw = RiskAssessmentFramework()
    risk = fw.identify_risk(name="before", description="d", category="ops",
                            likelihood=0.5, impact=0.5)
    assert fw.get_report()["residual_exposure"] == 0
    fw._risks[risk.risk_id] = Risk(
        risk_id=risk.risk_id, name="after", description="d", category="ops",
        likelihood=1.0, impact=1.0, risk_score=1.0, risk_level="critical",
        inherent_risk=1.0, residual_risk=0.9, status="identified",
        created_at=risk.created_at)
    swapped = fw.get_report()
    assert swapped["total_risks"] == 1 and swapped["critical_risks"] == 1
    assert swapped["residual_exposure"] == 0.9
    assert swapped["top_risks"][0]["name"] == "after"

    fw2 = RiskAssessmentFramework()
    risk2 = fw2.identify_risk(name="x", description="d", category="ops",
                              likelihood=0.5, impact=0.5)
    assert fw2.get_report()["residual_exposure"] == 0
    fw2.create_treatment(risk2.risk_id, "mitigate", ["act"], expected_residual=0.1)
    treated = fw2.get_report()
    assert treated["residual_exposure"] == 0.1
    assert treated["total_treatments"] == 1


def test_forged_shape_valid_loader_payloads_degraded():
    fw = RiskAssessmentFramework()
    fw.identify_risk(name="x", description="d", category="ops",
                     likelihood=0.5, impact=0.5)
    real = fw.get_report()
    altered = dict(real, total_risks=999)
    assert truthful_risk_report(lambda: altered)["data_status"] == "degraded"
    manual = {k: v for k, v in real.items() if not k.startswith("_")}
    assert truthful_risk_report(lambda: manual)["data_status"] == "degraded"
    payload = fw.get_report()
    assert truthful_risk_report(lambda: payload)["data_status"] == "ok"
    # Single-use nonce: replaying the same authentic payload degrades.
    assert truthful_risk_report(lambda: payload)["data_status"] == "degraded"
    assert truthful_risk_report(fw.get_report)["data_status"] == "ok"


def test_keyboard_interrupt_and_system_exit_typed_degraded():
    for exc in (KeyboardInterrupt, SystemExit):
        degraded = truthful_risk_report(
            lambda e=exc: (_ for _ in ()).throw(e()))
        assert degraded["data_status"] == "degraded"


def test_deadline_bound_checked_before_conversion():
    import pytest
    fw = RiskAssessmentFramework()
    risk = fw.identify_risk(name="x", description="d", category="ops",
                            likelihood=0.5, impact=0.5)
    for bad in (10**400, -5, 0, float("inf"), float("nan"), True, "soon"):
        with pytest.raises(ValueError):
            fw.create_treatment(risk.risk_id, "mitigate", ["a"], deadline=bad)
    plan = fw.create_treatment(risk.risk_id, "mitigate", ["a"], deadline=1893456000)
    assert plan.deadline == 1893456000


def test_category_actions_bounds_secret_and_hostile_text():
    import pytest
    secret = "sk-" + "a" * 24
    fw = RiskAssessmentFramework()
    with pytest.raises(ValueError) as caught:
        fw.identify_risk(name=secret, description="d", category="ops",
                         likelihood=0.5, impact=0.5)
    assert secret not in str(caught.value)
    with pytest.raises(ValueError):
        fw.identify_risk(name="x", description="d", category="c" * 257,
                         likelihood=0.5, impact=0.5)
    risk = fw.identify_risk(name="x", description="d", category="ops",
                            likelihood=0.5, impact=0.5)
    with pytest.raises(ValueError) as caught:
        fw.create_treatment(risk.risk_id, "mitigate", [secret])
    assert secret not in str(caught.value)
    with pytest.raises(ValueError):
        fw.create_treatment(risk.risk_id, "mitigate", ["a"] * 51)
    with pytest.raises(ValueError):
        fw.create_treatment(risk.risk_id, "mitigate", ["a" * 1001])

    class Hostile(str):
        def strip(self):
            raise RuntimeError(secret)

    with pytest.raises(ValueError) as caught:
        fw.identify_risk(name=Hostile("x"), description="d", category="ops",
                         likelihood=0.5, impact=0.5)
    assert secret not in str(caught.value)


def test_forged_stored_risk_inf_not_complete():
    import math
    from cortex_api.risk_assessment_framework import Risk
    fw = RiskAssessmentFramework()
    fw._risks["bad"] = Risk(
        risk_id="bad", name="bad", category="ops", likelihood=0.5, impact=0.5,
        risk_score=math.inf, risk_level="critical", inherent_risk=math.inf,
        residual_risk=math.inf)
    report = fw.get_report()
    assert report["data_status"] == "degraded"
    assert report["complete"] is False
    assert report["invalid_records"] >= 1
    assert report["top_risks"] == [] and report["inherent_exposure"] == 0
    degraded = truthful_risk_report(fw.get_report)
    assert degraded["data_status"] == "degraded"
    assert degraded["total_risks"] is None


def test_m16_non_ascii_text_rejected():
    import pytest
    from cortex_api.risk_assessment_framework import _clean_text

    with pytest.raises(ValueError):
        _clean_text("caf\u00e9", max_len=512)


def test_muse11_residual_variants_hostile_shadow():
    import pytest
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2"):
        fw = RiskAssessmentFramework()
        with pytest.raises(ValueError):
            fw.identify_risk(name=bad, description="d", category="ops",
                             likelihood=0.5, impact=0.5)
    fw = RiskAssessmentFramework()
    fw.identify_risk(name="secretary-1", description="d", category="ops",
                     likelihood=0.5, impact=0.5)
    assert fw.get_report()["total_risks"] == 1
    def boom():
        raise KeyboardInterrupt("caller-text")
    degraded = truthful_risk_report(boom)
    assert degraded["data_status"] == "degraded"
    assert "caller-text" not in repr(degraded)
    fw = RiskAssessmentFramework()
    for n in ("a-b", "a_b", "a.b", "A-B"):
        fw.identify_risk(name=n, description="d", category="ops",
                         likelihood=0.5, impact=0.5)
    assert [r["name"] for r in fw.get_report()["top_risks"]] == ["a-b"] * 4
