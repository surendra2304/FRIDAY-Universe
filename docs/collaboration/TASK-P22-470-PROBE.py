#!/usr/bin/env python3
"""TASK-P22-470 independent probe (Stratex decl_0044 fresh-fill watch run 4).

Read-only checks run on Stratex-Server after the reconciler leg:
ledger re-derivation (rows/net/tail), rows since P22-463, union-fill count,
report key fields, active experiment and decl_0044 state. No venue writes;
no ledger writes; no smoke trade or forward probe.
"""
import json

LEDGER = "/opt/friday_universe/Stratex/state/fill_ledger.jsonl"
REPORT = "/tmp/muse7-p22470-report.json"
BEFORE = "/tmp/muse7-p22470-before.json"
ACTIVE = "/opt/friday_universe/Stratex/experiments/active_forward_experiment_id.txt"
EXPERIMENTS = "/opt/friday_universe/Stratex/self_experiments_data/experiments.jsonl"
P22463_LAST = "2026-12-03T09:39:35.600849+00:00"


def main():
    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    print("rows", len(rows), "net", round(sum(r.get("net_pnl", 0) for r in rows), 4))
    for r in rows[-6:]:
        print({k: r.get(k) for k in
               ["symbol", "side", "qty", "strategy", "lane", "engine",
                "exit_time", "gross_pnl", "fees", "net_pnl",
                "order_id", "recorded_at"]})
    since = [r for r in rows if (r.get("recorded_at") or "") > P22463_LAST]
    print("rows_since_p22463", len(since))
    for r in since:
        print({k: r.get(k) for k in
               ["symbol", "side", "qty", "strategy", "lane", "engine",
                "net_pnl", "order_id", "entry_order_id", "signal_id",
                "recorded_at"]})
    union = [r for r in rows
             if r.get("strategy") == "strategy_bollinger_donchian_union"
             or "union" in (r.get("strategy") or "")]
    print("union_strategy_rows_total", len(union))
    print("union_rows_since_p22463", len([r for r in since if r in union]))
    rep = json.load(open(REPORT))
    bef = json.load(open(BEFORE))
    print("status", rep.get("status"), "errors", rep.get("errors"))
    print("identity", rep.get("window_identity"))
    print("before ledger rows", bef.get("ledger", {}).get("rows"))
    print("report ledger rows", rep.get("ledger", {}).get("rows"))
    active = open(ACTIVE).read().strip()
    print("active", active)
    exp = json.load(open(
        f"/opt/friday_universe/Stratex/experiments/{active}.json"))
    print("experiment status", exp.get("status"),
          "strategy_name", exp.get("strategy_name"))
    hits = []
    for ln in open(EXPERIMENTS):
        if "decl_0044" in ln:
            d = json.loads(ln)
            hits.append({k: d.get(k) for k in
                         ["kind", "declaration_id", "trial", "verdict", "ts"]
                         if k in d})
    print("decl_0044_hits", hits[-4:])


if __name__ == "__main__":
    main()
