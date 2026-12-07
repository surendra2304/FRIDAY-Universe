#!/usr/bin/env python3
"""TASK-P22-114 re-proof probe part 4 (Muse TP1, 2026-12-07). Compact slices."""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22114_receipt.json"))
d = R["latest_daily"]["summary"]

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
changed = []
for i in range(min(len(bak), 96)):
    if bak[i] != cur[i]:
        changed.append((i + 1, bak[i].get("symbol"), bak[i].get("net_pnl", 0), cur[i].get("net_pnl", 0)))
print("DIFF changed_rows=%d" % len(changed))
for n, sym, b, c in changed:
    print("DIFF row %d %s bak_net=%.4f cur_net=%.4f delta=%.4f" % (n, sym, b, c, c - b))
print("DIFF bak_net=%.4f cur96_net=%.4f" % (
    sum(r.get("net_pnl", 0) for r in bak),
    sum(r.get("net_pnl", 0) for r in cur[:96])))

# daily remaining sections
for k in ["venue_account", "open_positions", "unmatched_zero_realized_fills",
          "aged_out_carry", "aged_out_unconfirmed", "resets_detected",
          "new_resets", "income_since_reset", "forward_window", "missing_closes"]:
    if k in d:
        print("DAILY[%s] %s" % (k, json.dumps(d[k])[:900]))

# scorecard: account equity + entrants count + daily breaker
sc = R["forward_scorecard"]
print("SC equity=%s breaker=%s entrants=%s" % (
    json.dumps(sc.get("account_equity_usd"))[:200],
    json.dumps(sc.get("daily_breaker"))[:300],
    len(sc.get("entrants", [])) if isinstance(sc.get("entrants"), list) else sc.get("entrants")))
print("SC active_alerts=%s" % json.dumps(sc.get("active_measurement_alerts"))[:600])

# closing state
print("CLOSE ledger_sha=%s rows=%d" % (
    hashlib.sha256(open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()).hexdigest()[:12],
    len(cur)))
hb = json.load(open(os.path.join(S, "daemon_heartbeat.json")))
print("CLOSE heartbeat ts=%s scan=%d unrealised=%.4f equity=%.2f realized=%.4f open=%d alerts=%s" % (
    hb.get("timestamp"), hb.get("scan_count"), hb.get("unrealized_pnl"),
    hb.get("total_equity"), hb.get("realized_pnl"), hb.get("open_positions"),
    hb.get("measurement_alerts")))
print("CLOSE scorecard_generated=%s" % sc.get("generated_at"))
