#!/usr/bin/env python3
"""TASK-P22-102 re-proof probe part 5 (Muse TP1, 2026-12-07).
Telegram sends + equity tail + final closing sha. Read-only."""
import hashlib, json, os
S = "/opt/friday_universe/Stratex/state"
def load_jsonl(p):
    out = []
    with open(p) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
tg = load_jsonl(os.path.join(S, "telegram_sends.jsonl"))
print("TG rows=%d first_msg=%s last_msg=%s" % (
    len(tg), tg[0].get("message_id"), tg[-1].get("message_id")))
print("TG first3=%s" % [(r.get("message_id"), r.get("send_type")) for r in tg[:3]])
print("TG last3=%s" % [(r.get("message_id"), r.get("send_type"), r.get("ts")) for r in tg[-3:]])
eq = load_jsonl(os.path.join(S, "equity_snapshots.jsonl"))
print("EQ rows=%d last=%s" % (len(eq), json.dumps(eq[-1])[:400]))
raw = open(os.path.join(S, "fill_ledger.jsonl"), "rb").read()
print("FINAL rows=%d sha=%s" % (
    len([x for x in raw.decode().splitlines() if x.strip()]),
    hashlib.sha256(raw).hexdigest()[:12]))
