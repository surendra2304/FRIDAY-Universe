#!/usr/bin/env python3
"""TASK-P22-463 independent probe (Stratex decl_0044 fresh-fill watch run 3).

Read-only checks run on Stratex-Server after the reconciler leg:
ledger re-derivation (rows/net/tail), report key fields, active
experiment state. No venue writes; no ledger writes.
"""
import json

LEDGER = "/opt/friday_universe/Stratex/state/fill_ledger.jsonl"
REPORT = "/tmp/muse7-p22463-report.json"
BEFORE = "/tmp/muse7-p22463-before.json"
EXP = "/opt/friday_universe/Stratex/experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json"
ACTIVE = "/opt/friday_universe/Stratex/experiments/active_forward_experiment_id.txt"


def main():
    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    print("rows", len(rows), "net", round(sum(r.get("net_pnl", 0) for r in rows), 4))
    for r in rows[-4:]:
        print({k: r.get(k) for k in
               ["symbol", "side", "qty", "strategy", "lane",
                "exit_time", "gross_pnl", "fees", "net_pnl",
                "order_id", "recorded_at"]})
    rep = json.load(open(REPORT))
    bef = json.load(open(BEFORE))
    print("status", rep.get("status"), "errors", rep.get("errors"))
    print("identity", rep.get("window_identity"))
    print("before ledger rows", bef.get("ledger", {}).get("rows"))
    print("active", open(ACTIVE).read().strip())
    exp = json.load(open(EXP))
    print("experiment status", exp.get("status"))


if __name__ == "__main__":
    main()
