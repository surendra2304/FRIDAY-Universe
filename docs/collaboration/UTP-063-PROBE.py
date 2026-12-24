"""UTP-063 probe: truthful risk report fresh service. Run from Cortex/apps/api/src."""
import sys
sys.path.insert(0,".")
from cortex_api.risk_assessment_framework import RiskAssessmentFramework
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
fw=RiskAssessmentFramework()
rep=fw.get_report(); print(rep)
check("empty store well-formed no-data, no invented risks",
      rep.get("data_status")=="no_data" and rep["total_risks"]==0 and rep["top_risks"]==[])
check("empty trend not declining", rep.get("trend") in ("no_data","stable"))
fw.identify_risk(name="fixture-risk",description="seeded",category="ops",
                 likelihood=0.5,impact=100.0,owner="fixture")
rep2=fw.get_report(); print(rep2)
check("seeded exactly expected record/totals",
      rep2.get("data_status")=="ok" and rep2["total_risks"]==1
      and len(rep2["top_risks"])==1 and rep2["top_risks"][0]["name"]=="fixture-risk")
# store unavailable control
try:
    from cortex_api.risk_assessment_framework import truthful_risk_report
except ImportError:
    truthful_risk_report=None
check("typed degraded API exists", truthful_risk_report is not None)
if truthful_risk_report:
    def boom(): raise ConnectionError("store down")
    deg=truthful_risk_report(boom); print(deg)
    check("unavailable typed incomplete/degraded, no invented items",
          deg.get("data_status")=="degraded" and deg.get("complete") is False
          and deg.get("top_risks")==[] and deg.get("total_risks") is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
