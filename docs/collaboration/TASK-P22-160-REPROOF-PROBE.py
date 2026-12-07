#!/usr/bin/env python3
"""TASK-P22-160 re-proof probe (Muse TP4, 2026-12-07).
Read-only live reads on Stratex-Server. Writes full receipt JSON to
/tmp/p22160_receipt.json on the server; prints compact slices.
Run-35 baseline (PR #3025, Muse 002, Dec 2; canonical run 35):
87 rows, sha d53bd540..., md5 7e608dc2..., net +85.2268, gross +98.4657,
fees 13.2389; window 78 rows / -109.8331 (binance 77 / -109.7852,
fees 3.5124; oanda -0.0478). Daily Dec-2 file (05:16:00Z):
RECONCILED residual -0.0341 vs 10.46. Missing closes 1 (LTCUSDT -9.4149);
aged-out carry 34 orders +26.6267, all income-confirmed.
Scorecard Binance DISCREPANCY +53.1653.
DUPLICATE NOTE: this filing duplicates P22-153's run (same 87-row ledger
sha d53bd540, same Dec-2 05:16:00Z daily report, same residual); P22-153
re-proof already MERGED (PR #4111). This leg independently re-derives the
same figures and files P22-160's own pack; coordinator to rule on the record.
First-88 anchor (run 36 filing): 88 rows, sha 4f5a98d9..., net +74.6047.
Live state since moved on: P22-153 re-proof read ledger 122 rows
sha e3b21c385b87, daily Dec-7 DISCREPANCY -60.6671, scorecard +291.6539;
P22-119 re-proof (run 36) same ledger sha, same daily, scorecard +271.2239.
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
first88 = "\n".join(lines[:88]) + "\n"
sha88 = hashlib.sha256(first88.encode()).hexdigest()
R["ledger"] = {
    "rows": len(rows), "sha256": sha,
    "first87_sha256": sha87,
    "first87_matches_run35": sha87.startswith("d53bd540"),
    "first88_sha256": sha88,
    "first88_matches_run36": sha88.startswith("4f5a98d9"),
    "net": round(sum(r.get("net_pnl", 0) for r in rows), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in rows), 4),
    "fees": round(sum(r.get("fees", 0) for r in rows), 4),
    "symbols": len({r.get("symbol") for r in rows}),
    "no_order_id": sum(1 for r in rows if not r.get("order_id")),
    "lanes": {}, "venues": {},
}
for r in rows:
    R["ledger"]["lanes"][r.get("lane", "unlabelled")] = R["ledger"]["lanes"].get(r.get("lane", "unlabelled"), 0) + 1
    R["ledger"]["venues"][r.get("venue")] = R["ledger"]["venues"].get(r.get("venue"), 0) + 1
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
p88 = rows[:88]
R["prefix88"] = {
    "net": round(sum(r.get("net_pnl", 0) for r in p88), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in p88), 4),
    "fees": round(sum(r.get("fees", 0) for r in p88), 4),
    "window_rows": sum(1 for r in p88 if (r.get("exit_time") or 0) >= WS),
    "window_net": round(sum(r.get("net_pnl", 0) for r in p88 if (r.get("exit_time") or 0) >= WS), 4),
}
p87 = rows[:87]
R["prefix87"] = {
    "net": round(sum(r.get("net_pnl", 0) for r in p87), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in p87), 4),
    "fees": round(sum(r.get("fees", 0) for r in p87), 4),
    "window_rows": sum(1 for r in p87 if (r.get("exit_time") or 0) >= WS),
    "window_net": round(sum(r.get("net_pnl", 0) for r in p87 if (r.get("exit_time") or 0) >= WS), 4),
}
R["new_rows"] = [
    {"n": i + 89, "symbol": r.get("symbol"), "side": r.get("side"),
     "exit_time": r.get("exit_time"), "net": r.get("net_pnl"),
     "strategy": r.get("strategy"), "lane": r.get("lane"),
     "order_id": r.get("order_id") or None}
    for i, r in enumerate(rows[88:])
]
R["new_rows_net"] = round(sum(r.get("net_pnl", 0) for r in rows[88:]), 4)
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
    R["forward_scorecard"] = load_json(os.path.join(S, "forward_scorecard.json"))
except Exception as e:
    R["forward_scorecard"] = {"error": str(e)}
try:
    R["heartbeat"] = load_json(os.path.join(S, "daemon_heartbeat.json"))
except Exception as e:
    R["heartbeat"] = {"error": str(e)}
try:
    R["trial_counter"] = load_json("/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json")
except Exception as e:
    R["trial_counter"] = {"error": str(e)}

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

# ---- Dec-3 backup diff ----
try:
    cur = rows
    bak = load_jsonl(os.path.join(S, "fill_ledger.jsonl.bak-20261203T141224Z"))
    changed = []
    for i in range(min(len(bak), 96)):
        if bak[i] != cur[i]:
            changed.append((i + 1, bak[i].get("symbol"), bak[i].get("net_pnl", 0), cur[i].get("net_pnl", 0)))
    R["backup_diff"] = {
        "bak_rows": len(bak), "changed_rows": len(changed), "changed": changed,
        "bak_net": round(sum(r.get("net_pnl", 0) for r in bak), 4),
        "cur96_net": round(sum(r.get("net_pnl", 0) for r in cur[:96]), 4),
    }
except Exception as e:
    R["backup_diff"] = {"error": str(e)}

with open("/tmp/p22160_receipt.json", "w") as f:
    json.dump(R, f, indent=2, default=str)

print("LEDGER rows=%d sha=%s first87_sha=%s first87_match_run35=%s first88_sha=%s first88_match_run36=%s" % (
    R["ledger"]["rows"], sha[:12], sha87[:12], R["ledger"]["first87_matches_run35"],
    sha88[:12], R["ledger"]["first88_matches_run36"]))
print("P88 net=%.4f gross=%.4f fees=%.4f window_rows=%d window_net=%.4f" % (
    R["prefix88"]["net"], R["prefix88"]["gross"], R["prefix88"]["fees"],
    R["prefix88"]["window_rows"], R["prefix88"]["window_net"]))
print("LEDGER net=%.4f gross=%.4f fees=%.4f g-f==net:%s symbols=%d no_order_id=%d lanes=%s venues=%s" % (
    R["ledger"]["net"], R["ledger"]["gross"], R["ledger"]["fees"],
    R["ledger"]["gross_minus_fees_eq_net"], R["ledger"]["symbols"],
    R["ledger"]["no_order_id"], R["ledger"]["lanes"], R["ledger"]["venues"]))
print("P87 net=%.4f gross=%.4f fees=%.4f window_rows=%d window_net=%.4f" % (
    R["prefix87"]["net"], R["prefix87"]["gross"], R["prefix87"]["fees"],
    R["prefix87"]["window_rows"], R["prefix87"]["window_net"]))
print("WINDOW rows=%d net=%.4f binance=%d/%.4f fees=%.4f oanda=%d/%.4f" % (
    R["window_exit_time"]["rows"], R["window_exit_time"]["net"],
    R["window_exit_time"]["binance_rows"], R["window_exit_time"]["binance_net"],
    R["window_exit_time"]["binance_fees"],
    R["window_exit_time"]["oanda_rows"], R["window_exit_time"]["oanda_net"]))
print("NEWROWS n=%d net=%.4f last=%s" % (
    len(R["new_rows"]), R["new_rows_net"], json.dumps(R["last_row"])[:300]))
for r in R["new_rows"]:
    print("NEW %s %s %s exit=%s net=%.4f lane=%s order=%s" % (
        r["n"], r["symbol"], r["side"], r["exit_time"], r["net"], r["lane"], r["order_id"]))
print("TRIAL %s" % json.dumps(R["trial_counter"])[:300])
print("EXP rows=%d LES rows=%d" % (R["experiments"]["rows"], R["lessons"]["rows"]))
print("REALIZED %s" % json.dumps(R["realized_pnl"])[:300])
print("EQUITY rows=%d last=%s" % (R["equity_snapshots"]["rows"], json.dumps(R["equity_snapshots"]["last2"])[:500]))
print("POSTAGS rows=%d tail=%s" % (R["position_tags"]["rows"], json.dumps(R["position_tags"]["tail"])[:300]))
print("TGSENDS rows=%d tail=%s" % (R["telegram_sends"]["rows"], json.dumps(R["telegram_sends"]["tail"])[:300]))
print("HEARTBEAT %s" % json.dumps(R["heartbeat"])[:600])
print("BACKUPDIFF %s" % json.dumps(R["backup_diff"])[:800])
d = R["latest_daily"]["summary"]
print("DAILY file=%s topkeys=%s" % (R["latest_daily"]["file"], list(d.keys())))
for k in ["status", "residual", "tolerance", "errors", "generated_at", "run_at_utc"]:
    if k in d:
        print("DAILY %s=%s" % (k, json.dumps(d[k])[:300]))
for k in ["matching", "window_identity", "venue_gap", "venue_vs_ledger", "gaps", "unmatched", "reconciliation", "summary"]:
    if k in d:
        print("DAILY[%s] %s" % (k, json.dumps(d[k])[:1200]))
sc = R["forward_scorecard"]
print("SC topkeys=%s" % list(sc.keys()))
def walk(o, path=""):
    if isinstance(o, dict):
        if "unexplained" in o:
            print("SC unexplained@%s %s" % (path, json.dumps(o)[:800]))
        for k, v in o.items():
            walk(v, path + "/" + str(k))
walk(sc)
for k in ["binance_futures", "binance", "venues", "generated_at", "generated"]:
    if k in sc:
        print("SC[%s] %s" % (k, json.dumps(sc[k])[:1500]))
print("SC equity=%s breaker=%s" % (json.dumps(sc.get("account_equity", sc.get("equity")))[:200], json.dumps(sc.get("daily_breaker"))[:200]))
