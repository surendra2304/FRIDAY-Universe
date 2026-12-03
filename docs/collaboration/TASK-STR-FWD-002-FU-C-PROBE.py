#!/usr/bin/env python3
"""TASK-STR-FWD-002-FU-C probe: read back governed risk bounds on Stratex-Server.

Read-only. Prints configured caps (env + code constants), heartbeat scan
state, ledger counts and no-breach fields. Run on Stratex-Server.
"""
import json

ENV = "/opt/friday_universe/Stratex/.env"
STATE = "/opt/friday_universe/Stratex/state"

def env_value(key):
    for line in open(ENV):
        if line.startswith(key + "="):
            return line.strip().split("=", 1)[1]
    return None

print("RISK_PER_TRADE_PCT", env_value("STRATEX_RISK_PER_TRADE_PCT"))
print("MAX_HEAT_PCT", env_value("STRATEX_MAX_HEAT_PCT_PER_STRATEGY"))
print("MAX_DAILY_LOSS_PCT", env_value("STRATEX_MAX_DAILY_LOSS_PCT"))
print("ENSEMBLE_ALLOWLISTED", "strategy_ensemble_book_4023" in (env_value("STRATEX_STRATEGY_ALLOWLIST") or ""))

guard = open("/opt/friday_universe/Stratex/measurement/forward_guard.py").read()
print("DD_LIMIT_PCT_0.05", "DD_LIMIT_PCT = 0.05" in guard)

hb = json.load(open(f"{STATE}/daemon_heartbeat.json"))
print("HEARTBEAT", hb["timestamp"], "scan", hb["scan_count"], hb["last_cycle"])
print("EQUITY", hb["total_equity"], "DAILY_HIT", hb["daily_loss_limit_hit"], "OPEN", hb["open_positions"])

rows = [json.loads(l) for l in open(f"{STATE}/fill_ledger.jsonl") if l.strip()]
print("LEDGER_ROWS", len(rows), "DECL_0044_ROWS", sum(1 for r in rows if "decl_0044" in str(r)))
eq, ds = hb["total_equity"], hb["daily_start_equity"]
print("BUDGETS per_trade", round(eq * 0.001, 2), "heat", round(eq * 0.02, 2),
      "daily", round(ds * 0.03, 2), "dd", round(eq * 0.05, 2))
