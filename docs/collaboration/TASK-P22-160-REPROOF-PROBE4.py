#!/usr/bin/env python3
"""TASK-P22-160 re-proof probe part 4 (Muse TP4, 2026-12-07).
Scorecard deep-dive from the receipt + breaker summary. Read-only."""
import json

R = json.load(open("/tmp/p22160_receipt.json"))
sc = R["forward_scorecard"]
print("SC-KEYS %s" % list(sc.keys()))
print("SC-ACCOUNT-EQUITY %s" % json.dumps(sc.get("account_equity_usd"))[:400])
print("SC-ENTRANTS %s" % json.dumps(sc.get("entrants"))[:600])
rec = sc.get("reconciliation")
print("SC-REC-TYPE %s" % type(rec).__name__)
print("SC-REC %s" % json.dumps(rec)[:4000])
br = sc.get("daily_breaker", {})
days = br.get("days", [])
worst = max(days, key=lambda d: abs(d.get("realized_net", 0))) if days else None
print("SC-BREAKER-DAYS n=%d tripped=%d worst=%s" % (
    len(days), sum(1 for d in days if d.get("tripped")), json.dumps(worst)[:300]))
today = [d for d in days if d.get("day") == "2026-12-07"]
print("SC-BREAKER-TODAY %s" % json.dumps(today)[:300])
d = R["latest_daily"]["summary"]
print("DAILY-LEDGER %s" % json.dumps(d.get("ledger"))[:800])
print("DAILY-WINDOW-START %s epoch=%s" % (d.get("window_start"), d.get("window_start_epoch")))
