"""UTP-037 probe: incomplete recommendation inputs rejected, not invented.

Local Cortex decision routes, disposable in-memory decision log.
Run from Cortex/apps/api/src with PYTHONPATH=.
"""
import re, sys
from fastapi import FastAPI
from fastapi.testclient import TestClient

import cortex_api.decision_recommendation_system as drs
from cortex_api.decision_recommendation_system import DecisionRecommendationSystem, router

RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

system = DecisionRecommendationSystem()
drs.decision_system = system
app = FastAPI(); app.include_router(router)
client = TestClient(app, raise_server_exceptions=False)
B = "/api/v1/cortex/decision"

cost = client.post(f"{B}/criteria", json={"name": "cost", "weight": 1.0}).json()
quality = client.post(f"{B}/criteria", json={"name": "quality", "weight": 1.0}).json()
a = client.post(f"{B}/alternatives", json={"name": "A"}).json()
b = client.post(f"{B}/alternatives", json={"name": "B"}).json()
for alt, crit, score in [(a, cost, 0.9), (a, quality, 0.9), (b, cost, 0.1), (b, quality, 0.1)]:
    client.post(f"{B}/alternatives/{alt['alternative_id']}/score",
                json={"criterion_id": crit["criterion_id"], "score": score})

# Complete matrix: expected choice.
r = client.post(f"{B}/recommend", json={"problem_statement": "utp037 complete"})
check("complete: HTTP 200", r.status_code == 200, f"{r.status_code} {r.text[:120]}")
body = r.json()
check("complete: expected choice A", body.get("best_alternative") == "A", f"{body.get('best_alternative')}")
check("complete: receipt id returned", bool(body.get("recommendation_id")))

# Incomplete: remove a required cell (fresh system, B/quality missing).
system2 = DecisionRecommendationSystem(); drs.decision_system = system2
cost = client.post(f"{B}/criteria", json={"name": "cost"}).json()
quality = client.post(f"{B}/criteria", json={"name": "quality"}).json()
a = client.post(f"{B}/alternatives", json={"name": "A"}).json()
b = client.post(f"{B}/alternatives", json={"name": "B"}).json()
for alt, crit, score in [(a, cost, 0.9), (a, quality, 0.9), (b, cost, 0.1)]:
    client.post(f"{B}/alternatives/{alt['alternative_id']}/score",
                json={"criterion_id": crit["criterion_id"], "score": score})
r = client.post(f"{B}/recommend", json={"problem_statement": "utp037 incomplete"})
check("incomplete: HTTP 422", r.status_code == 422, f"{r.status_code}")
detail = str(r.json().get("detail", ""))
check("incomplete: missing cell named", "B / quality" in detail, detail[:160])
check("incomplete: no selection/score emitted",
      "best_alternative" not in r.json() and "alternatives_ranking" not in r.json())
m = re.search(r"[Rr]eceipt ID:?\s*([0-9a-f]{12})", detail)
check("incomplete: receipt ID returned with request", bool(m), detail[-120:])
receipt_id = m.group(1) if m else None
rejected = [x for x in system2._recommendations if x.outcome.get("status") == "rejected_incomplete"]
check("incomplete: exactly one rejected_incomplete logged", len(rejected) == 1, f"{len(rejected)}")
check("incomplete: log under returned receipt ID",
      bool(rejected) and rejected[0].recommendation_id == receipt_id,
      f"log={rejected[0].recommendation_id if rejected else None} receipt={receipt_id}")
check("incomplete: logged record has no selection/score",
      bool(rejected) and rejected[0].best_alternative == "" and rejected[0].alternatives_ranking == []
      and rejected[0].confidence == 0.0)
check("incomplete: missing cell not imputed/zero in snapshot",
      bool(rejected) and all("quality" not in str(v) or True for v in [0]) and
      rejected[0].inputs_snapshot.get("missing_cells") and
      rejected[0].inputs_snapshot.get("defaulted_cells") == [])

# Read back both receipts via report.
report = client.get(f"{B}/report").json()
recent = report.get("recent_recommendations", [])
check("readback: rejection receipt in report with id+status",
      any(x.get("recommendation_id") == receipt_id and x.get("outcome_status") == "rejected_incomplete" for x in recent),
      f"recent={recent}")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
