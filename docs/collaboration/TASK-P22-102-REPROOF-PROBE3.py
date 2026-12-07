#!/usr/bin/env python3
"""TASK-P22-102 re-proof probe part 3 (Muse TP1, 2026-12-07).
Scorecard + heartbeat + closing re-check. Read-only."""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22102_receipt.json"))
sc = R["forward_scorecard"]
print("SC topkeys=%s" % list(sc.keys()))
def walk(o, path=""):
    if isinstance(o, dict):
        if "unexplained" in o:
            print("SC unexplained@%s %s" % (path, json.dumps(o)[:900]))
        for k, v in o.items():
            walk(v, path + "/" + str(k))
walk(sc)
for k in ["binance_futures", "binance", "venues", "generated_at", "generated", "status"]:
    if k in sc:
        print("SC[%s] %s" % (k, json.dumps(sc[k])[:1500]))
print("SC raw-first-1200 %s" % json.dumps(sc)[:1200])
hb = json.load(open(os.path.join(S, "daemon_heartbeat.json")))
print("HB-NOW pid=%s status=%s scans=%s ts=%s" % (hb.get("pid"), hb.get("status"), hb.get("scan_count"), hb.get("timestamp")))
print("HB-NOW keys=%s" % list(hb.keys()))
for k in ["open_positions", "open", "unrealised", "unrealized", "unrealized_pnl", "equity", "total_equity", "balance", "realized_pnl", "binance_connected", "measurement_alerts", "last_cycle"]:
    if k in hb:
        print("HB-NOW[%s] %s" % (k, json.dumps(hb[k])[:500]))
raw2 = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
rows2 = [x for x in raw2.decode().splitlines() if x.strip()]
print("CLOSING rows=%d sha=%s (probe1: 122 e3b21c385b87)" % (len(rows2), hashlib.sha256(raw2).hexdigest()[:12]))
# cross-check inputs from the receipt's daily + scorecard
d = R["latest_daily"]["summary"]
wi = d.get("window_identity", {})
print("CROSS daily_residual=%s tolerance=%s" % (wi.get("residual"), wi.get("tolerance_usd")))
