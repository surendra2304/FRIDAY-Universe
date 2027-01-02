"""UTP-046 probe: scheduler windows vs scored cohorts, separately. Run from Futuris/."""
import os, sys
os.environ.setdefault("DATABASE_URL","oracle+oracledb://u:p@host:1521/?service_name=x")
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from futuris.services.scheduler_verification import (
        WindowReceipt, verify_scheduler_and_scoring)
except ImportError:
    WindowReceipt=None
check("scheduler verification API exists", WindowReceipt is not None)
if WindowReceipt:
    # Three successive windows, fixed clock ids; oldest cohort outcomes present.
    receipts=[WindowReceipt("2026-12-01T00",("f1","f2")),
              WindowReceipt("2026-12-01T01",("f3",)),
              WindowReceipt("2026-12-01T02",("f4",))]
    report=verify_scheduler_and_scoring(
        expected_window_ids=["2026-12-01T00","2026-12-01T01","2026-12-01T02"],
        receipts=receipts,
        outcomes={"f1":105.0,"f2":180.0},          # oldest cohort only
        scored_forecast_ids={"f1","f2"},           # persisted score read-back
        evidence_class="synthetic")
    print(report)
    cov=report["scheduled_coverage"]
    check("exactly three distinct window receipts",
          cov["present"]==["2026-12-01T00","2026-12-01T01","2026-12-01T02"] and cov["missing"]==[])
    sp=report["scoring_persistence"]
    check("score receipt tied to oldest eligible cohort + outcomes",
          sp["cohort_window_id"]=="2026-12-01T00" and sp["forecast_ids"]==["f1","f2"]
          and sp["outcomes"]=={"f1":105.0,"f2":180.0} and sp["persisted"] is True)
    check("quality separate, not claimed for synthetic",
          report["forecast_quality"]["status"]=="not_claimed")
    # Missing window + outcome-less forecast
    report2=verify_scheduler_and_scoring(
        expected_window_ids=["2026-12-01T00","2026-12-01T01","2026-12-01T02"],
        receipts=[receipts[0],receipts[2]],
        outcomes={"f1":105.0},                     # f2 outcome-less
        scored_forecast_ids={"f1"},
        evidence_class="synthetic")
    print(report2)
    check("missing window named", report2["scheduled_coverage"]["missing"]==["2026-12-01T01"])
    check("outcome-less forecast not scored / named unscored",
          report2["scoring_persistence"]["forecast_ids"]==["f1"]
          and report2["scoring_persistence"]["unscored_no_outcome"]==["f2"])
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
