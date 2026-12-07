#!/usr/bin/env python3
"""TASK-P22-208 re-proof probe part 7 (Muse TP1, 2026-12-07).
Targeted leftovers from probe 2 + fresh scorecard reconciliation + closing sha.
Read-only."""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22208_receipt.json"))
d = R["latest_daily"]["summary"]
print("DAILY file=%s" % R["latest_daily"]["file"])
print("DAILY[open_positions] %s" % json.dumps(d.get("open_positions"))[:600])
print("DAILY[unmatched_zero] %s" % json.dumps(d.get("unmatched_zero_realized_fills"))[:300])
print("DAILY[new_resets] %s" % json.dumps(d.get("new_resets"))[:300])
print("DAILY[income] %s" % json.dumps(d.get("income_since_reset"))[:400])
print("DAILY[ledger] %s" % json.dumps(d.get("ledger"))[:400])
sc = R["forward_scorecard"]
print("SC generated=%s source=%s" % (sc.get("generated_at"), sc.get("source")))
print("SC-REC %s" % json.dumps(sc.get("reconciliation"))[:2500])
print("SC-ALERTS %s" % json.dumps(sc.get("active_measurement_alerts"))[:400])
print("SC-EQUITY %s src=%s" % (sc.get("account_equity_usd"), sc.get("account_equity_source")))
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if "unexplained" in k.lower() or "discrep" in k.lower():
                print("SC-KEY %s = %s" % (path + "/" + str(k), json.dumps(v)[:400]))
            walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i)
walk(sc)
raw = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
parts = raw.split(b"\n")
print("LINE87-END %r" % parts[86][-80:])
print("LINE1 %r" % parts[0][:200])
print("CLOSING rows=%d sha=%s" % (
    len([x for x in raw.decode().splitlines() if x.strip()]),
    hashlib.sha256(raw).hexdigest()))
print("RECEIPT-BYTES %d" % os.path.getsize("/tmp/p22208_receipt.json"))
