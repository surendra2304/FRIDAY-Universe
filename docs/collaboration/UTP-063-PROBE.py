"""UTP-063 probe: truthful risk report. Run from Cortex/apps/api/src."""
import math, sys
sys.path.insert(0, ".")
from cortex_api.risk_assessment_framework import Risk, RiskAssessmentFramework, truthful_risk_report
RESULTS = []
def check(name, ok):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name)
fw = RiskAssessmentFramework(); rep = fw.get_report()
check("empty no-data, no invented risks", rep["data_status"] == "no_data" and rep["total_risks"] == 0 and rep["top_risks"] == [])
check("empty trend not declining", rep["trend"] in ("no_data", "stable"))
risk = fw.identify_risk(name="fixture-risk", description="seeded", category="ops", likelihood=0.5, impact=1.0, owner="fixture")
rep2 = fw.get_report()
check("seeded exact", rep2["data_status"] == "ok" and rep2["total_risks"] == 1 and rep2["top_risks"][0]["name"] == "fixture-risk")
check("authentic loader accepted", truthful_risk_report(fw.get_report)["data_status"] == "ok")
check("forged shape-valid degraded", truthful_risk_report(lambda: dict(rep2, total_risks=999))["data_status"] == "degraded")
deg = truthful_risk_report(lambda: (_ for _ in ()).throw(ConnectionError("store down")))
check("unavailable typed degraded", deg["data_status"] == "degraded" and deg["complete"] is False and deg["total_risks"] is None and deg["top_risks"] == [])
try:
    truthful_risk_report(lambda: (_ for _ in ()).throw(KeyboardInterrupt())); check("KeyboardInterrupt propagates", False)
except KeyboardInterrupt:
    check("KeyboardInterrupt propagates", True)
fw.create_treatment(risk.risk_id, "mitigate", ["act"], expected_residual=0.1)
check("treatment residual reflected", fw.get_report()["residual_exposure"] == 0.1)
try:
    fw.create_treatment(risk.risk_id, "mitigate", ["act"], deadline=10**400); check("huge deadline ValueError", False)
except ValueError:
    check("huge deadline ValueError", True)
fw._risks["bad"] = Risk(risk_id="bad", name="bad", category="ops", likelihood=0.5, impact=0.5, risk_score=math.inf, risk_level="critical", inherent_risk=math.inf, residual_risk=math.inf)
forged = fw.get_report()
check("forged stored inf not complete", forged["data_status"] == "degraded" and forged["complete"] is False and all(r["name"] != "bad" for r in forged["top_risks"]))
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
