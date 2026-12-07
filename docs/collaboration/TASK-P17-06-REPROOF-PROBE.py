#!/usr/bin/env python3
"""TASK-P17-06 re-proof probe 1 (Muse TP1, 2026-12-07).
Read-only live reads on Stratex-Server.
Re-proof of TASK-P17-06 (Stratex fill-ledger reconciliation run 11,
orig PR #2666, Muse TP10, Nov 30): the merged STR-044 daily reconciler
run live + independent re-sum; window identity residual -0.0341 USDT
vs tolerance 10.51, RECONCILED.

Run-11 baseline (TASK-P17-06-EVIDENCE.md, Stratex-Server ledger):
85 rows, sha256 ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0,
net +105.8976, gross 118.9587, fees 13.0611; window (exit_time >=
1794722389 = 2026-11-15T11:29:49+05:30): 76 rows, net -89.1623
(Binance -89.1145, fees 3.3346; OANDA -0.0478); 74 rows without order_id;
last row 2026-11-29T00:01:33Z (ADAUSDT -1.1914); venue realised -68.6022,
missing close LTCUSDT -9.4149 (1), aged-out carry +26.6267 (34 orders).

This probe re-reads the CURRENT ledger, checks the first-85 prefix against
the run-11 baseline, lists post-baseline rows, and reads the fresh daily
reconciliation + forward scorecard + daemon state. Read-only: no order,
no ledger write, no daemon touch.
Run on Stratex-Server via bridge run_shell: python3 /tmp/p1706_probe1.py
Writes receipt JSON to /tmp/p1706_receipt1.json on the server.
"""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = {"probe": "TASK-P17-06-REPROOF-PROBE1"}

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
first85 = "\n".join(lines[:85]) + "\n"
sha85 = hashlib.sha256(first85.encode()).hexdigest()
R["ledger"] = {
    "rows": len(rows), "sha256": sha,
    "first85_sha256": sha85,
    "first85_matches_run11": sha85.startswith("ec7f05e7"),
    "net": round(sum(r.get("net_pnl", 0) for r in rows), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in rows), 4),
    "fees": round(sum(r.get("fees", 0) for r in rows), 4),
    "no_order_id": sum(1 for r in rows if not r.get("order_id")),
    "last_row": rows[-1] if rows else None,
}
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
p85 = rows[:85]
R["prefix85"] = {
    "net": round(sum(r.get("net_pnl", 0) for r in p85), 4),
    "gross": round(sum(r.get("gross_pnl", 0) for r in p85), 4),
    "fees": round(sum(r.get("fees", 0) for r in p85), 4),
    "window_rows": sum(1 for r in p85 if (r.get("exit_time") or 0) >= WS),
    "window_net": round(sum(r.get("net_pnl", 0) for r in p85 if (r.get("exit_time") or 0) >= WS), 4),
}
R["new_rows"] = [
    {"n": i + 86, "symbol": r.get("symbol"), "side": r.get("side"),
     "exit_time": r.get("exit_time"), "net": r.get("net_pnl"),
     "strategy": r.get("strategy"), "lane": r.get("lane"),
     "order_id": r.get("order_id") or None}
    for i, r in enumerate(rows[85:])
]
R["new_rows_net"] = round(sum(r.get("net_pnl", 0) for r in rows[85:]), 4)

# ---- daemon-adjacent state ----
try:
    R["realized_pnl"] = load_json(os.path.join(S, "realized_pnl.json"))
except Exception as e:
    R["realized_pnl"] = {"error": str(e)}
try:
    eq = load_jsonl(os.path.join(S, "equity_snapshots.jsonl"))
    R["equity_snapshots"] = {"rows": len(eq), "last2": eq[-2:]}
except Exception as e:
    R["equity_snapshots"] = {"error": str(e)}
try:
    R["forward_scorecard"] = load_json(os.path.join(S, "forward_scorecard.json"))
except Exception as e:
    R["forward_scorecard"] = {"error": str(e)}
try:
    R["heartbeat"] = load_json(os.path.join(S, "daemon_heartbeat.json"))
except Exception as e:
    R["heartbeat"] = {"error": str(e)}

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

with open("/tmp/p1706_receipt1.json", "w") as f:
    json.dump(R, f, indent=2)
print(json.dumps(R, indent=2))
