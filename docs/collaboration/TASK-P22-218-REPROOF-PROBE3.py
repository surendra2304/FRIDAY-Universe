#!/usr/bin/env python3
"""TASK-P22-218 re-proof probe part 3 (Muse TP4, 2026-12-07).
Heartbeat now + scorecard breaker/alerts + telegram/equity tails + final sha.
Read-only."""
import hashlib, json, os

S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22218_receipt.json"))

hb_now = json.load(open(os.path.join(S, "daemon_heartbeat.json")))
print("HB-NOW %s" % json.dumps(hb_now)[:900])
sc = R["forward_scorecard"]
print("SC-GEN %s" % json.dumps({k: sc.get(k) for k in ("generated_at", "generated", "generated_utc", "as_of", "timestamp") if k in sc})[:300])
print("SC-BREAKER %s" % json.dumps(sc.get("daily_breaker"))[:600])
print("SC-ALERTS %s" % json.dumps(sc.get("active_measurement_alerts"))[:900])
print("SC-UNREALIZED-NOW %s" % json.dumps(sc.get("unrealized_now"))[:200])
tg = [json.loads(x) for x in open(os.path.join(S, "telegram_sends.jsonl")) if x.strip()]
print("TG rows=%d last3=%s" % (len(tg), json.dumps(tg[-3:])[:900]))
eq = [json.loads(x) for x in open(os.path.join(S, "equity_snapshots.jsonl")) if x.strip()]
print("EQ rows=%d last=%s" % (len(eq), json.dumps(eq[-1])[:400]))
pt = [json.loads(x) for x in open(os.path.join(S, "position_tags.jsonl")) if x.strip()]
print("PT rows=%d last=%s" % (len(pt), json.dumps(pt[-1])[:400]))
rp = json.load(open(os.path.join(S, "realized_pnl.json")))
print("REALIZED-NOW %s" % json.dumps(rp)[:300])
tc = json.load(open("/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json"))
print("TRIAL-NOW %s" % json.dumps(tc)[:300])
raw = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
print("FINAL rows=%d sha=%s" % (
    len([x for x in raw.decode().splitlines() if x.strip()]),
    hashlib.sha256(raw).hexdigest()))
