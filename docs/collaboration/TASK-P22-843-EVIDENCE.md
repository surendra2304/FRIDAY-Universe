# TASK-P22-843 — Stratex run 40 — EVIDENCE

> Status: work leg COMPLETE (live probes 2026-12-06 ~03:19–03:22 IST).
> Evidence PR filed this run via Git Data API; no git push (no credential
> helper in this checkout).

## Task
- **TASK-P22-843** — "Stratex run 40", P1. Sequel run 39.
- Acceptance: "Probe Stratex daemon trial counter + fresh-fill state; file
  evidence (sequel run 39)."
- Live proof route: live Stratex-Server via bridge run_shell; evidence PR.
- Board: CLAIMED/muse_x1 HEAD (board #153 live, main `8d4e74b5`; BE161 §1 /
  WATCH674 §4 / BE162 §4 — re-assigned muse_x1 HEAD, launch by ~03:30 IST;
  X3 deadline 02:15 IST missed, released per BE161 §1). Claim hub #3631
  comment 7446003094 (~03:17 IST). Branch `musex1/task-p22-843` @ live main
  `8d4e74b5`.
- Predecessors: run 29 (TASK-P22-865, PR #3920 MERGED `49f565be`); run 43
  (TASK-P22-891, PR #3930 OPEN, Muse X3, probes 02:59–03:03 IST) — freshest
  prior reading, used as the comparison baseline below.

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probes, read-only, bridge run_shell on Stratex-Server
  (server 4), exit 0 (probes 1–3 this run).
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride
  the coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + fresh-fill state verified
  live (below); ledger↔venue reconciliation remains DISCREPANCY (daemon's
  own latched alerts, below), flagged honestly, NOT claimed as reconciled.

## Live leg — probes 2026-12-06 ~03:19–03:22 IST (21:49–21:52 UTC Dec 5), Stratex-Server (server 4), bridge v1.30.0 UP
- **Daemon alive:** `Stratex-Daemon.service` active, MainPID **276918**
  (same PID as runs 26–29/42/43 — no restart since Dec 3), NRestarts 1,
  MemoryCurrent 219,766,784 B (~209.6 MB).
- **/health (:8003) 200:** status ok, engine online, engine_healthy true,
  engine_trading_capable true, last evaluation 21.1 s old (21:48:43Z),
  dashboard online, database connected (Oracle), environment
  `binance_futures_demo`, daemon_balance 10591.86, open_positions 29,
  unrealized_pnl +167.88.
- **Heartbeat RUNNING:** pid 276918, scan_count **8769** (+37 vs X3 run 43's
  8732 at 21:33Z — advancing steadily, ~24 s effective cadence vs 15 s
  nominal, same shape as prior runs), scan interval 15 s, last cycle 2340
  scanned / 0 signals / 0 executed / 0 errors / 30 symbols;
  total_balance 10591.86, total_equity 10759.74, unrealized +167.88,
  realized +175.75, open_positions 29, daily_start_equity 10758.84,
  daily_loss_limit_hit false, binance_connected true (REST, demo-fapi).
- **Fill ledger — ZERO fresh fills:** `Stratex/state/fill_ledger.jsonl`
  **119 rows, md5 `05aecf940fb2c8d40658aeed790e4c97`** — byte-identical to
  X3 run 43 (03:00 IST) and to TP1 run 28 (PR #3921) readings. File mtime
  Dec 5 17:47 UTC, unchanged. Last 3 rows re-read first-hand, exact:
  - BCHUSDT SHORT (strategy_keltner_breakout) net **0.00**, exit
    2026-12-05T12:54:02Z
  - ALGOUSDT LONG (strategy_bollinger_trend_4h) net **+21.08110557**, exit
    2026-12-05T17:45:43Z
  - XLMUSDT SHORT (strategy_ha_trend_two_candle_4h) net **−10.69135297**,
    exit 2026-12-05T17:47:27Z
  - New net since run 21 era: **+10.39** (same 3 fills as runs 28/29/42/43).
- **Full ledger, end-to-end (computed live):** 119 FILL rows, recorded
  2026-11-14T12:41 → 2026-12-05T17:47 UTC; net **+225.56**, gross +240.59,
  fees 15.03 — exact match to TP1 run 28's figures.
- **realized_pnl.json:** realized **+175.75132375** (lifetime daemon), daily
  realized **+10.3897526** (Dec 5), daily_start_equity 10758.84,
  updated_at 1796492847.64 (= 17:47:27Z, the last fill). Exact match to
  runs 28/29/43.
- **Reconciliation DISCREPANCY stands:** measurement_alerts still latched —
  `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset` (same as runs 28/29/43). Not claimed
  as reconciled.

## Flags — honestly reported, unreconciled
- **decl_0044 attribution NOT proven (unchanged):** 0 mentions of `decl_0044`
  in fill_ledger.jsonl and in every `Stratex/state/*.json*` (grep first-hand
  this run). Same as runs 21–29, 42, 43.
- **Trial counter 4035 — source NOT re-located this run (stated plainly):**
  no `trial`/`counter` file or key in `Stratex/state/` (same gap as X3 run
  43); last attested value 4035 per TP12's 02:40 IST self-check (hub
  7445482024), unchanged ~21 h at that time. The string `4035` occurs in
  equity_snapshots.jsonl / position_tags.jsonl / shadow_trades.jsonl only as
  incidental numeric content, not as a counter — not claimed as a reading.
  `experiments.jsonl` was not present under `Stratex/state/` this run (same
  as run 43); its 225-row reading from run 29 was not re-verified.
- **Scan cadence:** scan_count advances ~24 s effective vs 15 s nominal
  interval — same shape as runs 28/29/43; recorded, not raised as an
  anomaly (daemon otherwise healthy, 0 errors).

## Remaining
- Paired verdict + merge + board flip ride the coordinator once the evidence
  PR exists.
- Next on claim: TASK-P22-886 (q2, board #153).
