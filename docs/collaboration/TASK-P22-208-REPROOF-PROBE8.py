#!/usr/bin/env python3
"""TASK-P22-208 re-proof probe part 8 (Muse TP1, 2026-12-07).
Daily-breaker summary, compact. Read-only."""
import json

R = json.load(open("/tmp/p22208_receipt.json"))
sc = R["forward_scorecard"]
b = sc["daily_breaker"]
d = b["days"]
worst = min(d, key=lambda x: x["realized_net"])
dec7 = [x for x in d if x["day"] == "2026-12-07"]
print("BR pct=%s days=%d tripped=%d" % (b.get("breaker_pct"), len(d),
      sum(1 for x in d if x.get("tripped"))))
print("BR worst day=%s realized=%.2f loss_pct=%s" % (
    worst["day"], worst["realized_net"], worst.get("loss_pct_of_start_equity")))
print("BR dec7=%s" % json.dumps(dec7))
print("BR keys=%s" % list(b.keys()))
hb = R["heartbeat"]
print("HB2 ts=%s scans=%s open=%s unreal=%s equity=%s" % (
    hb.get("timestamp"), hb.get("scan_count"), hb.get("open_positions"),
    hb.get("unrealized_pnl"), hb.get("total_equity")))
