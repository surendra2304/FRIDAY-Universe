"""UTP-065 probe: fit-cost cap. Run from Futuris/."""
import os,sys
os.environ.setdefault("DATABASE_URL","oracle+oracledb://u:p@host:1521/?service_name=x")
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from futuris.services.fit_cost_cap import FitCostBudget
except ImportError:
    FitCostBudget=None
check("fit cost budget API exists", FitCostBudget is not None)
if FitCostBudget:
    budget=FitCostBudget(cap_units=10)
    fitted=[]
    def fit(job): fitted.append(job); return {"score_receipt":f"score-{job}"}
    r1=budget.submit("job-a",cost_units=4,fit=fit)
    r2=budget.submit("job-b",cost_units=6,fit=fit)   # at cap total 10
    r3=budget.submit("job-c",cost_units=1,fit=fit)   # over cap
    print(r1,r2,r3,budget.spent_units)
    check("below+at cap admitted with receipts",
          r1["status"]=="admitted" and r2["status"]=="admitted"
          and r1["score_receipt"]=="score-job-a" and budget.spent_units==10)
    check("over-cap deferred before fitting, no fabricated score",
          r3["status"]=="deferred_over_cap" and "job-c" not in fitted
          and r3.get("score_receipt") is None)
    r1b=budget.submit("job-a",cost_units=4,fit=fit)
    check("replay no double-count", r1b["status"]=="duplicate" and budget.spent_units==10
          and fitted.count("job-a")==1)
    check("cap unchanged, accuracy not claimed",
          budget.cap_units==10 and r1.get("accuracy_claimed") is False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
