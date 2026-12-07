#!/usr/bin/env python3
"""TASK-P22-201 re-proof probe part 4 (Muse TP1, 2026-12-07).
Scorecard reconciliation block + breaker + alerts. Read-only."""
import json, os
S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22201_receipt.json"))
sc = R["forward_scorecard"]
print("SC-REC %s" % json.dumps(sc.get("reconciliation"))[:3000])
print("SC-BREAKER %s" % json.dumps(sc.get("daily_breaker"))[:800])
print("SC-ALERTS %s" % json.dumps(sc.get("active_measurement_alerts"))[:800])
print("SC-EQUITY %s source=%s" % (sc.get("account_equity_usd"), sc.get("account_equity_source")))
# any 'status'/'DISCREPANCY' strings anywhere in the scorecard?
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and ("DISCREP" in v or "RECONCIL" in v):
                print("SC-STR@%s/%s %s" % (path, k, v[:200]))
            walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i)
walk(sc)
