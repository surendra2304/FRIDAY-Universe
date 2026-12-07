#!/usr/bin/env python3
"""TASK-P17-06 re-proof probe 2 (Muse TP1, 2026-12-07).
Read-only live reads on Stratex-Server.
Per-symbol window aggregation for the run-11 prefix (first 85 ledger rows),
diffed row-for-row against the run-11 per-symbol table in
TASK-P17-06-EVIDENCE.md §2, plus the current full-window table.
Run on Stratex-Server via bridge run_shell: python3 /tmp/p1706_probe2.py
Writes receipt JSON to /tmp/p1706_receipt2.json on the server.
"""
import json, os
from collections import defaultdict

S = "/opt/friday_universe/Stratex/state"
WS = 1794722389

# run-11 per-symbol window table (evidence §2): symbol -> (rows, net)
RUN11 = {
    "AAVEUSDT": (1, 0.0), "ADAUSDT": (5, -33.1858), "ALGOUSDT": (4, -2.1276),
    "APTUSDT": (1, 0.0), "ARBUSDT": (1, 0.0), "ATOMUSDT": (4, -0.7904),
    "AVAXUSDT": (3, -20.6058), "BCHUSDT": (1, 0.0), "BNBUSDT": (1, 0.0),
    "BTCUSDT": (4, 8.0792), "DOGEUSDT": (4, -5.2915), "DOTUSDT": (3, 10.9385),
    "ETCUSDT": (2, -10.1619), "ETHUSDT": (3, -20.3867), "FILUSDT": (1, 0.0),
    "HBARUSDT": (3, 10.0176), "INJUSDT": (1, 0.0), "LINKUSDT": (4, 1.8418),
    "LTCUSDT": (2, 0.0), "MANAUSDT": (1, 0.0), "NEARUSDT": (4, -0.9046),
    "OPUSDT": (1, 0.0), "SANDUSDT": (3, 10.1942), "SOLUSDT": (4, -31.5362),
    "SUIUSDT": (3, -14.0632), "TRXUSDT": (1, 0.0), "UNIUSDT": (3, 10.1544),
    "USDJPY": (2, -0.0478), "VETUSDT": (2, 20.2573), "XLMUSDT": (1, 0.0),
    "XRPUSDT": (3, -21.5439),
}

def load_jsonl(p):
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out

def agg(rows):
    t = defaultdict(lambda: [0, 0.0])
    for r in rows:
        if (r.get("exit_time") or 0) >= WS:
            t[r.get("symbol")][0] += 1
            t[r.get("symbol")][1] += r.get("net_pnl", 0)
    return {k: (v[0], round(v[1], 4)) for k, v in sorted(t.items())}

rows = load_jsonl(os.path.join(S, "fill_ledger.jsonl"))
R = {"probe": "TASK-P17-06-REPROOF-PROBE2", "ledger_rows": len(rows)}
pre = agg(rows[:85])
R["prefix85_window_by_symbol"] = pre
diffs = []
for sym, (n, net) in RUN11.items():
    got = pre.get(sym)
    if got is None:
        diffs.append((sym, "MISSING", (n, net)))
    elif got[0] != n or abs(got[1] - net) > 0.0001:
        diffs.append((sym, "DIFF", (n, net), got))
for sym in pre:
    if sym not in RUN11:
        diffs.append((sym, "EXTRA", pre[sym]))
R["prefix85_vs_run11_diffs"] = diffs
R["prefix85_matches_run11_table"] = len(diffs) == 0
R["full_window_by_symbol"] = agg(rows)
R["full_window_rows"] = sum(v[0] for v in agg(rows).values())
R["full_window_net"] = round(sum(v[1] for v in agg(rows).values()), 4)
new_win = [r for r in rows[85:] if (r.get("exit_time") or 0) >= WS]
R["new_window_rows"] = len(new_win)
R["new_window_net"] = round(sum(r.get("net_pnl", 0) for r in new_win), 4)

with open("/tmp/p1706_receipt2.json", "w") as f:
    json.dump(R, f, indent=2)
print(json.dumps(R, indent=2))
