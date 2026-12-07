#!/usr/bin/env python3
"""TASK-P22-114 re-proof probe (Muse TP1, 2026-12-07).
Read-only live reads on Stratex-Server. Prints a tight summary; writes a
full receipt JSON to /tmp/p22114_receipt.json on the server.
Run-30 baseline (PR #2906, Muse 4, Dec 1): 87 rows, sha d53bd540..., net
+85.2268, window 78 rows / -109.8331, scorecard DISCREPANCY +50.45.
Window start epoch 1794722389 (2026-11-15T11:29:49+05:30).
"""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = {}

def load_jsonl(p):
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out

def load_json(p):
    with open(p) as f:
        return json.load(f)

# ---- fill ledger ----
led_path = os.path.join(S, "fill_ledger.jsonl")
raw = open(led_path, "rb").read()
lines = raw.decode().splitlines()
rows = [json.loads(x) for x in lines if x.strip()]
sha = hashlib.sha256(raw).hexdigest()
first87 = "\n".join(lines[:87]) + "\n"
sha87 = hashlib.sha256(first87.encode()).hexdigest()
R["ledger"] = {
    "rows": len(rows), "sha256": sha,
    "first87_sha256": sha87,
    "first87_matches_run30": sha87.startswith("d53bd540"),
    "net": round(sum(r.get("net_pnl", 0) for r in rows), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in rows), 4),
    "fees": round(sum(r.get("fees", 0) for r in rows), 4),
    "symbols": len({r.get("symbol") for r in rows}),
    "no_order_id": sum(1 for r in rows if not r.get("order_id")),
    "lanes": {},
    "venues": {},
}
for r in rows:
    R["ledger"]["lanes"][r.get("lane", "unlabelled")] = R["ledger"]["lanes"].get(r.get("lane", "unlabelled"), 0) + 1
    R["ledger"]["venues"][r.get("venue")] = R["ledger"]["venues"].get(r.get("venue"), 0) + 1
# arithmetic check: gross - fees == net ?
R["ledger"]["gross_minus_fees_eq_net"] = abs((R["ledger"]["gross"] - R["ledger"]["fees"]) - R["ledger"]["net"]) < 0.01

WS = 1794722389
win = [r for r in rows if (r.get("exit_time") or 0) >= WS]
R["window_exit_time"] = {
    "rows": len(win),
    "net": round(sum(r.get("net_pnl", 0) for r in win), 4),
    "binance_rows": sum(1 for r in win if r.get("venue") == "binance_futures"),
    "binance_net": round(sum(r.get("net_pnl", 0) for r in win if r.get("venue") == "binance_futures"), 4),
    "binance_fees": round(sum(r.get("fees", 0) for r in win if r.get("venue") == "binance_futures"), 4),
    "oanda_rows": sum(1 for r in win if r.get("venue") != "binance_futures"),
    "oanda_net": round(sum(r.get("net_pnl", 0) for r in win if r.get("venue") != "binance_futures"), 4),
}
win87 = [r for r in rows[:87] if (r.get("exit_time") or 0) >= WS]
R["window_prefix87"] = {"rows": len(win87), "net": round(sum(r.get("net_pnl", 0) for r in win87), 4)}
# new rows since run 30
R["new_rows"] = [
    {"n": i + 88, "symbol": r.get("symbol"), "side": r.get("side"),
     "exit_time": r.get("exit_time"), "net": r.get("net_pnl"),
     "strategy": r.get("strategy"), "lane": r.get("lane"),
     "order_id": r.get("order_id") or None}
    for i, r in enumerate(rows[87:])
]
R["new_rows_net"] = round(sum(r.get("net_pnl", 0) for r in rows[87:]), 4)
R["last_row"] = rows[-1]

# ---- daemon-adjacent state ----
R["realized_pnl"] = load_json(os.path.join(S, "realized_pnl.json"))
eq = load_jsonl(os.path.join(S, "equity_snapshots.jsonl"))
R["equity_snapshots"] = {"rows": len(eq), "last2": eq[-2:]}
pt = load_jsonl(os.path.join(S, "position_tags.jsonl"))
R["position_tags"] = {"rows": len(pt), "tail": pt[-1] if pt else None}
tg = load_jsonl(os.path.join(S, "telegram_sends.jsonl"))
R["telegram_sends"] = {"rows": len(tg), "tail": tg[-1] if tg else None}
exp = load_jsonl("/opt/friday_universe/Stratex/self_experiments_data/experiments.jsonl")
les = load_jsonl("/opt/friday_universe/Stratex/self_experiments_data/lessons.jsonl")
R["experiments"] = {"rows": len(exp)}
R["lessons"] = {"rows": len(les)}
try:
    R["measurement_alerts"] = load_json(os.path.join(S, "measurement_alerts.json"))
except Exception as e:
    R["measurement_alerts"] = {"error": str(e)}
try:
    R["forward_scorecard"] = load_json(os.path.join(S, "forward_scorecard.json"))
except Exception as e:
    R["forward_scorecard"] = {"error": str(e)}
try:
    R["scorecard"] = load_json(os.path.join(S, "scorecard.json"))
except Exception as e:
    R["scorecard"] = {"error": str(e)}

# ---- reconciliation dir ----
rec_dir = os.path.join(S, "reconciliation")
files = sorted(os.listdir(rec_dir))
R["reconciliation_files"] = [
    {"name": n, "mtime": os.path.getmtime(os.path.join(rec_dir, n))}
    for n in files
]
daily = [n for n in files if n.startswith("daily_") and n.endswith(".json")]
if daily:
    latest = sorted(daily)[-1]
    d = load_json(os.path.join(rec_dir, latest))
    R["latest_daily"] = {"file": latest, "summary": d}

with open("/tmp/p22114_receipt.json", "w") as f:
    json.dump(R, f, indent=2, default=str)

print("LEDGER rows=%d sha=%s first87_sha=%s first87_match_run30=%s" % (
    R["ledger"]["rows"], sha[:12], sha87[:12], R["ledger"]["first87_matches_run30"]))
print("LEDGER net=%.4f gross=%.4f fees=%.4f g-f==net:%s symbols=%d no_order_id=%d lanes=%s venues=%s" % (
    R["ledger"]["net"], R["ledger"]["gross"], R["ledger"]["fees"],
    R["ledger"]["gross_minus_fees_eq_net"], R["ledger"]["symbols"],
    R["ledger"]["no_order_id"], R["ledger"]["lanes"], R["ledger"]["venues"]))
print("WINDOW exit_time rows=%d net=%.4f binance=%d/%.4f fees=%.4f oanda=%d/%.4f" % (
    R["window_exit_time"]["rows"], R["window_exit_time"]["net"],
    R["window_exit_time"]["binance_rows"], R["window_exit_time"]["binance_net"],
    R["window_exit_time"]["binance_fees"], R["window_exit_time"]["oanda_rows"],
    R["window_exit_time"]["oanda_net"]))
print("WINDOW prefix87 rows=%d net=%.4f (run30 said 78 / -109.8331)" % (
    R["window_prefix87"]["rows"], R["window_prefix87"]["net"]))
print("NEW rows=%d net=%.4f last_exit=%s last_symbol=%s" % (
    len(R["new_rows"]), R["new_rows_net"], R["last_row"].get("exit_time"),
    R["last_row"].get("symbol")))
print("REALIZED %s" % json.dumps(R["realized_pnl"])[:300])
print("EQUITY rows=%d last=%s" % (R["equity_snapshots"]["rows"], json.dumps(eq[-1])[:300]))
print("POS_TAGS rows=%d tail=%s" % (R["position_tags"]["rows"], json.dumps(pt[-1])[:300] if pt else None))
print("TELEGRAM rows=%d tail=%s" % (R["telegram_sends"]["rows"], json.dumps(tg[-1])[:300] if tg else None))
print("EXP rows=%d LESSONS rows=%d" % (len(exp), len(les)))
print("ALERTS %s" % json.dumps(R["measurement_alerts"])[:600])
print("REC_FILES %s" % [n["name"] for n in R["reconciliation_files"]][-8:])
print("RECEIPT_BYTES %d" % os.path.getsize("/tmp/p22114_receipt.json"))
