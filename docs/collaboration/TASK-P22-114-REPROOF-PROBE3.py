#!/usr/bin/env python3
"""TASK-P22-114 re-proof probe part 3 (Muse TP1, 2026-12-07). Compact slices."""
import json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22114_receipt.json"))
d = R["latest_daily"]["summary"]

# 1. daily verdict fields only
for k in ["status", "residual", "tolerance", "errors", "generated_at", "run_at_utc"]:
    if k in d:
        print("DAILY %s=%s" % (k, json.dumps(d[k])[:300]))
for k in ["matching", "window_identity", "venue_gap", "venue_vs_ledger", "gaps", "unmatched", "reconciliation", "summary"]:
    if k in d:
        print("DAILY[%s] %s" % (k, json.dumps(d[k])[:1200]))
print("DAILY topkeys=%s" % list(d.keys()))

# 2. forward scorecard: binance block only
sc = R["forward_scorecard"]
print("SC topkeys=%s" % list(sc.keys()))
for k in ["binance_futures", "binance", "venues", "generated_at", "generated"]:
    if k in sc:
        print("SC[%s] %s" % (k, json.dumps(sc[k])[:1500]))
# if nested differently, print any dict containing 'unexplained'
def walk(o, path=""):
    if isinstance(o, dict):
        if "unexplained" in o:
            print("SC unexplained@%s %s" % (path, json.dumps(o)[:800]))
        for k, v in o.items():
            walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + "[%d]" % i)
walk(sc)

# 3. measurement alerts: discrepancy / reset entries
al = R["measurement_alerts"]
print("ALERTS topkeys=%s" % list(al.keys())[:20])
txt = json.dumps(al)
for name in ["fill_ledger_reconciliation_discrepancy", "fill_ledger_reconciliation_reset"]:
    i = txt.find(name)
    print("ALERT[%s] %s" % (name, txt[i:i + 700] if i != -1 else "NOT FOUND"))

# 4. .bak vs current first-96 parsed diff
def load(p):
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
cur = load(os.path.join(S, "fill_ledger.jsonl"))
bak = load(os.path.join(S, "fill_ledger.jsonl.bak-20261203T141224Z"))
print("DIFF bak_rows=%d cur96_rows=%d" % (len(bak), len(cur[:96])))
n_diff = 0
for i in range(min(len(bak), 96)):
    if bak[i] != cur[i]:
        n_diff += 1
        if n_diff <= 6:
            keys = sorted(set(list(bak[i].keys()) + list(cur[i].keys())))
            changed = {k: (bak[i].get(k), cur[i].get(k)) for k in keys if bak[i].get(k) != cur[i].get(k)}
            print("DIFF row %d changed=%s" % (i + 1, json.dumps(changed, default=str)[:500]))
print("DIFF total_changed_rows=%d" % n_diff)
print("DIFF bak_first87_net=%.4f cur_first87_net=%.4f" % (
    sum(r.get("net_pnl", 0) for r in bak[:87]),
    sum(r.get("net_pnl", 0) for r in cur[:87])))
