#!/usr/bin/env python3
"""TASK-P22-201 re-proof probe part 6 (Muse TP1, 2026-12-07).
Full sha values for the evidence file. Read-only."""
import hashlib, json
S = "/opt/friday_universe/Stratex/state"
R = json.load(open("/tmp/p22201_receipt.json"))
print("FULL ledger_sha=%s" % R["ledger"]["sha256"])
print("FULL first87_sha=%s" % R["ledger"]["first87_sha256"])
raw = open(S + "/fill_ledger.jsonl", "rb").read()
parts = raw.split(b"\n")
print("FULL sha121=%s" % hashlib.sha256(b"\n".join(parts[:121]) + b"\n").hexdigest())
bak = open(S + "/fill_ledger.jsonl.bak-20261203T141224Z", "rb").read()
print("FULL bak_sha=%s" % hashlib.sha256(bak).hexdigest())
bparts = bak.split(b"\n")
print("FULL bak_sha87=%s" % hashlib.sha256(b"\n".join(bparts[:87]) + b"\n").hexdigest())
print("RECEIPT-BYTES %d" % len(json.dumps(R)))
