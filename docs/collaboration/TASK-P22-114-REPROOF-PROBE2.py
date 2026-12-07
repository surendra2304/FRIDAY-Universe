#!/usr/bin/env python3
"""TASK-P22-114 re-proof probe part 2 (Muse TP1, 2026-12-07).
Reads /tmp/p22114_receipt.json + live files on Stratex-Server.
Prints only the slices the evidence needs.
"""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22114_receipt.json"))

rows = []
with open(os.path.join(S, "fill_ledger.jsonl")) as f:
    for line in f:
        line = line.strip()
        if line:
            rows.append(json.loads(line))

# 1. first-87 content check vs run 30
p87 = rows[:87]
print("P87 net=%.4f gross=%.4f fees=%.4f" % (
    sum(r.get("net_pnl", 0) for r in p87),
    sum(r.get("gross_pnl", 0) for r in p87),
    sum(r.get("fees", 0) for r in p87)))
print("P87 last=%s" % json.dumps(p87[-1])[:400])
print("P87 row1=%s" % json.dumps(p87[0])[:300])

# 2. new rows compact
for r in R["new_rows"]:
    print("NEW %s %s %s exit=%s net=%.4f lane=%s order=%s" % (
        r["n"], r["symbol"], r["side"], r["exit_time"], r["net"], r["lane"], r["order_id"]))

# 3. Dec-3 backup file
bak = os.path.join(S, "fill_ledger.jsonl.bak-20261203T141224Z")
if os.path.exists(bak):
    braw = open(bak, "rb").read()
    blines = braw.decode().splitlines()
    brows = [json.loads(x) for x in blines if x.strip()]
    print("BAK rows=%d sha=%s net=%.4f" % (
        len(brows), hashlib.sha256(braw).hexdigest()[:12],
        sum(r.get("net_pnl", 0) for r in brows)))
    print("BAK last=%s" % json.dumps(brows[-1])[:300])

# 4. latest daily file
d = R["latest_daily"]["summary"]
print("DAILY file=%s" % R["latest_daily"]["file"])
print(json.dumps(d, indent=1, default=str)[:4500])

# 5. forward scorecard
sc = R["forward_scorecard"]
print("SCORECARD keys=%s" % list(sc.keys())[:10])
print(json.dumps(sc, indent=1, default=str)[:4500])
