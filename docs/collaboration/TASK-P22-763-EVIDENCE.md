# TASK-P22-763 — Stratex: decl_0044 fresh-fill watch run 28 — EVIDENCE

> Status: work leg COMPLETE (live probes 2026-12-06 ~01:48–01:56 IST).
> Evidence PR filed this run via Git Data API (push_files.py); no git commands in
> the repo clones. Probe raw output filed as
> `docs/collaboration/TASK-P22-763-PROBE-OUTPUT.txt` in the same PR.

## Task
- **TASK-P22-763** — "Stratex: decl_0044 fresh-fill watch run 28", P1.
- Acceptance: "Read the daemon fill/close ledger on S1 end-to-end, reconcile against
  venue positions/history, file forward-window state (fills, closes, net P&L) as
  evidence."
- Live proof route: live Stratex-Server via bridge run_shell; evidence PR.
- Board: CLAIMED/muse_tp1, head (board #151; claimed hub 7444693688; branch
  `musetp1/task-p22-763-stratex-decl-0044-run-28` @ live main `2dcbdf2d`).
- Predecessor: TASK-P22-752 (run 27) — PR #3790 MERGED `8aa892cd`
  (M6 VERIFIED 6200544556 PARTIAL; CI 16/16).

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probes, read-only, bridge run_shell on Stratex-Server (server 4),
  exit 0 (probes 1–5 this run).
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride the
  coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + fresh fills + forward-window
  state verified live (below); ledger↔venue reconciliation is DISCREPANCY
  (daemon's own status, below), flagged honestly, NOT claimed as reconciled.

## Live leg — probes 2026-12-06 ~01:48–01:56 IST, Stratex-Server (server 4), bridge UP
- **Daemon alive:** PID 276918 since Dec 3 (same PID as runs 26/27 — no restart);
  heartbeat RUNNING, scan_count 8559, 15 s interval held; last cycle 2340 scanned /
  0 signals / 0 executed / 0 errors; binance_connected true (REST, demo-fapi);
  total_balance 10587.59–10589.27, total_equity 10781.30, unrealized +192.02–195.02,
  realized +175.75, open_positions 29, daily_loss_limit_hit false,
  daily_start_equity 10758.84 (Dec 5). /health (:8003) 200, engine online,
  trading-capable, evaluation 18.5 s old, dashboard online, DB connected (Oracle).
- **Fresh fills CONTINUE — 3 new closes since run 27's 09:57 UTC daily recon**
  (fill_ledger.jsonl 116 → 119 rows; all FORWARD_TEST, binance_futures,
  SL_TP_BROKER):
  - BCHUSDT SHORT (strategy_keltner_breakout) net **0.00** exit 12:54:02 UTC
    (flagged — zero-net class, see below)
  - ALGOUSDT LONG (strategy_bollinger_trend_4h) net **+21.08** exit 17:45:43 UTC
  - XLMUSDT SHORT (strategy_ha_trend_two_candle_4h) net **−10.69** exit 17:47:27 UTC
  - New net **+10.39** = daily_realized_pnl +10.3897526 in realized_pnl.json,
    exact match.
- **Full ledger, end-to-end:** 119 FILL rows, recorded 2026-11-14T12:41 →
  2026-12-05T17:47 UTC; net **+225.56**, gross +240.59, fees 15.03; 21 strategies
  (dow_effect 30, ha_trend_one_candle_4h 24, donchian_turtle_n20_b26_4h 19, …).
  Cross-check: 09:57 recon 116 rows net +215.17 + 3 new fills +10.39 = +225.56,
  exact.
- **Venue account (daily recon 09:57 UTC, demo-fapi):** wallet 10566.94, margin
  10736.11, unrealized +169.18, available 10048.38; 30 open positions then, 29 now
  (health 20:18 UTC). position_tags.jsonl 212 rows, last tag 20:00:12 UTC
  (ALGOUSDT LONG 638.4 @ 0.12718, order 436361673).
- **Forward window** (window_start 2026-11-15T11:29:49+05:30): 107 fills /
  ledger net +20.11 at 09:57; 152 closes on venue; venue true net +269.58;
  income since reset REALIZED_PNL +214.15, COMMISSION −14.31, FUNDING_FEE +0.53,
  TRANSFER +15000.03 (reset boundary Nov 19: 3× 0.01 + 3× 5000.0 USDT).
- **Scorecard 20:08 UTC:** ledger window net +30.55 (108 fills), baseline equity
  5000.0, current equity 5438.55, expected 5030.55, unexplained **+408.00** vs
  $5.00 tolerance → DISCREPANCY.

## Flags — honestly reported, unreconciled
- **Reconciliation DISCREPANCY stands** (daemon's own daily-recon status +
  forward_scorecard + active measurement_alerts
  `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset`):
  10 venue closes have no ledger row (+232.26 USDT realized: BTCUSDT +60.63,
  ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, MANAUSDT +20.64, …);
  forward-window identity residual −60.67 vs tolerance 10.74 (venue realized
  214.15 vs expected 274.82); 98/116 ledger rows carry no order_id, so
  row-to-venue traceability rests on price/qty/time matching (matching classes:
  NO_MATCH 89, EXIT_ONLY 8, BOTH 16, ENTRY_ONLY 1; matched exit realized 49.32
  vs matched ledger net 47.65; no diffs over 0.5).
- Scorecard window fills 108 vs recon-method 110 (107 at 09:57 + 3 new) — 2-row
  count difference between two daemon-produced artifacts, unresolved; both agree
  on DISCREPANCY status.
- 19 unmatched zero-realized venue orders; 35 aged-out missing closes carried in
  the identity (+17.21).
- Zero-net fills persist (BCHUSDT 0.00 this run; same class as run 27's 5 flagged).
- decl_0044 counter comparison still OWED (carried from run 27; source not
  located — 0 mentions in ledger/state; not claimed).
- state/account_balance.json is stale (1078.59, Nov 3) — not used.

## Remaining
- Paired verdict + merge + board flip ride the coordinator once the evidence PR
  exists.
- Next on claim: TASK-P22-788 (Cortex run 42, q2, board #151).
