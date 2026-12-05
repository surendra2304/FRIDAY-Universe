# TASK-P22-752 — Stratex: decl_0044 fresh-fill watch run 27 — EVIDENCE

> Status: work leg COMPLETE (live probe 2026-12-05 ~09:19–09:25 IST). Evidence PR filed
> this run via WATCH623 §2 route (a) — verified Git Data API (gh.py), API-only; no git
> commands in the repo clones (execution-risk check tripped again this run on
> repo-content reads). Probe raw output filed verbatim as
> `docs/collaboration/TASK-P22-752-PROBE-OUTPUT.txt` in the same PR.

## Task
- **TASK-P22-752** — "Stratex: decl_0044 fresh-fill watch run 27", P1.
- Acceptance: "Live probe of the Stratex daemon trial counter and fresh-fill state; file
  probe evidence (sequel of run 26, P22-732)."
- Live proof route: live Stratex daemon on Stratex-Server; ledger read-back; evidence PR.
- Board: HEAD/muse_tp1 (board #122; claimed hub 7431361159).
- Predecessor: TASK-P22-732 (run 26) — PR #3753 MERGED `e8a1bf23`.

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probe, read-only, bridge run_shell on Stratex-Server (server 4), exit 0.
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride the coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + fresh fills verified live (below);
  decl_0044 counter comparison OWED (source not located); zero-P&L fills and the
  open-positions mismatch flagged unreconciled (below).

## Live leg — probe 2026-12-05 ~09:19–09:25 IST, Stratex-Server (server 4), bridge UP
- **Daemon alive:** Stratex-Daemon.service active (running) since Thu 2026-12-03 10:42:35 UTC
  (1d 17h); Main PID 276918 — same PID as run 26 (no restart); Memory 217.2M / 512M cap
  (peak 228.9M); Stratex.service active (running), Main PID 276782.
- **Heartbeat fresh:** state/daemon_heartbeat.json RUNNING, PID 276918, 03:49:15Z;
  scan_count 6340 (was 5419 at run 26, ~15s interval held); last cycle 2340 scanned /
  0 signals / 0 executed / 0 errors; binance_connected true; total_balance 10566.94,
  total_equity 10749.60, unrealized +182.66, realized +165.36, open_positions 30,
  daily_loss_limit_hit false, daily_start_equity 10758.84 (Dec 5).
- **Fresh fills CONTINUE — 11 closes in the forward window** (fill_ledger.jsonl 105 → 116
  lines since run 26; all FORWARD_TEST, binance_futures, SL_TP_BROKER, all SHORT):
  - ADAUSDT SHORT net **+19.72** exit 03:55:49 IST Dec 5
  - INJUSDT SHORT net **0.00** exit 04:10:56 IST (flagged — see below)
  - BTCUSDT SHORT net **+60.43** exit 04:15:55 IST
  - VETUSDT SHORT net **+21.36** exit 04:17:25 IST
  - SOLUSDT SHORT net **+20.87** exit 04:17:52 IST
  - MANAUSDT SHORT net **0.00** exit 04:19:19 IST (flagged)
  - ATOMUSDT SHORT net **+20.28** exit 04:37:44 IST
  - XRPUSDT SHORT net **0.00** exit 04:38:54 IST (flagged)
  - ETCUSDT SHORT net **0.00** exit 04:39:36 IST (flagged)
  - DOTUSDT SHORT net **0.00** exit 04:40:03 IST (flagged)
  - ALGOUSDT SHORT (strategy_ha_trend_one_candle_4h) net **−10.86** exit 05:16:48 IST
  - Window net: **+131.81**. Realized P&L 33.55 → 165.36 = **+131.81, exact match**.
- **P&L:** state/realized_pnl.json — realized +165.36, daily_realized 0.0 (Dec 5, new UTC
  day), daily_start_equity 10758.84, daily_loss_limit_hit false,
  updated_at 1796429054.90 (05:34:14 IST).
- **Health:** forward_health.json all OK (market_data / strategy / portfolio /
  reconciliation); persistence LOCAL_EPHEMERAL_ONLY, cloud_persistence NOT_CONFIGURED
  (standing). forward_reconciliation.jsonl tail status OK (latest 05:30:16 IST).
  heartbeat.json last_process_heartbeat = last_market_data = 1796442576.71 (fresh).
- **Testnet ledger agrees:** testnet_trade_ledger.jsonl tail is the same ALGOUSDT fill
  (source MULTI_VENUE_RECONCILIATION).
- **Paper lane (separate — do not conflate):** paper_trade_ledger.jsonl 3 → 5 lines; 2 new
  closes exit 05:30:32 IST Dec 5 — BNBUSDT SHORT net **+196.61**, NEARUSDT LONG net
  **−99.98** (strategy_bollinger_donchian_union). Paper net +96.63 in-window.

## Flags — honestly reported, unreconciled
- 5 of 11 new fills record net_pnl exactly 0.0 (INJ, MANA, XRP, ETC, DOT) despite
  entry ≠ exit prices (e.g. ETCUSDT SHORT 5.659 → 5.199, qty 14.63, gross 0.0; DOTUSDT
  SHORT 0.6728 → 0.6095, qty 102.7, gross 0.0). Data-quality anomaly, not breakevens.
- Heartbeat open_positions **30** vs active_trades.json `[]` (0 entries) — same standing
  mismatch as run 26 (28 vs 0).
- forward_scorecard.json equity **5416.49** (snapshot @02:53:39Z) vs heartbeat
  total_equity **10749.60** — different bases (same class as run 26).
- measurement_alerts standing: `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset`.
- decl_0044: **0 mentions** in fill_ledger.jsonl, bot.log (incl. .1–.5), state/*.json and
  top-level *.json; 0 'trial' lines in bot.log; no `decl_*` id anywhere in bot.log.
  TP12's counter-4031 / last-trial-decl_0053 source STILL NOT located — /tmp holds
  p22709 probe files (another task) but no p22528 file. Counter comparison OWED,
  not claimed.
- state/account_balance.json is stale (1078.59, updated 2026-11-03) — not used.

## Remaining
- Paired verdict + merge + board flip ride the coordinator once the evidence PR exists.
- Next on claim: TASK-P22-750 (Cortex escalation-ratio run 40, q2, WATCH633 §2, rides
  board #123).
