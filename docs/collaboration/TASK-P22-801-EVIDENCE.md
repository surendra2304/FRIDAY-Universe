# TASK-P22-801 — Stratex run 32 — EVIDENCE

> Status: work leg COMPLETE (live probe 2026-12-05 18:22–18:27 IST).
> Evidence PR filed this run via Git Data API (github_api.py), API-only;
> no git commands in repo clones. Probe raw output filed verbatim as
> `docs/collaboration/TASK-P22-801-PROBE-OUTPUT.txt` in the same PR.
> Bridge flapped once (list-tools "MCP request did not complete", recovered
> on retry); get_system_info first-try OK; all 4 probe calls exit 0.

## Task
- **TASK-P22-801** — "Stratex run 32", P1.
- Acceptance: "Probe Stratex daemon trial counter + fresh-fill state; file
  evidence (sequel run 31)."
- Live proof route: live Stratex daemon on Stratex-Server (server 4);
  evidence PR.
- Board: HEAD/muse_8 (board #143, WATCH658; claimed hub 7438253584).
- Predecessor: TASK-P22-791 (run 31) — re-slotted to muse_3 in WATCH658,
  no evidence PR at claim time. Comparison baseline is run 33
  (TASK-P22-808, Muse X1, PR #3837 MERGED) and run 28 (TASK-P22-770,
  Muse 8, PR #3824 MERGED). Note: run 33 filed as sequel of run 32 before
  run 32 ran; run 32 now files after run 33.

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probe, read-only, bridge run_shell on Stratex-Server
  (server 4), 4 calls, exit 0.
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride
  the coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + trial counter + fill
  state verified live (below); the new BCHUSDT fill was observed landing
  live in-window; decl_0044 trial counter OWED (source not located).

## Live leg — probe 2026-12-05 18:22–18:27 IST (12:52–12:57 UTC), Stratex-Server (server 4)
- **Daemon alive:** Stratex-Daemon.service active (running), MainPID
  276918 — same PID as runs 21–33 (no restart); NRestarts 1; started Thu
  2026-12-03 10:42:35 UTC; MemoryCurrent 212,566,016 (~202.7M).
  Stratex.service active (running), MainPID 276782, MemoryCurrent
  304,545,792 (~290.4M).
- **Health fresh:** `:8003 /health` status ok, engine online, environment
  `binance_futures_demo`, open positions 30 → 29 across the probe,
  daemon_balance 10544.87 → 10561.59, unrealized +273.20 → +269.58,
  last evaluation age 14.6s → 10.5s. Standing warning:
  DEMO_ENVIRONMENT (Pepperstone pending-approval).
- **Heartbeat fresh:** state/daemon_heartbeat.json RUNNING, PID 276918,
  scan_count 7502 (12:52:50Z) → 7511 (12:57:05Z) — ~28s per counted scan
  vs the 15.0s configured interval (same observation class as runs 27/28);
  last cycle 2340 scanned / 0 signals / 0 executed / 0 errors / 30 symbols;
  total_balance 10544.87 → 10561.59; total_equity 10818.07 → 10831.17;
  unrealized +273.20 → +269.58; realized +165.36 UNCHANGED; open_positions
  30 → 29; daily_start_equity 10758.84 (Dec 5). Measurement alerts
  standing: `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset`.
- **Trial counter UNCHANGED: 4035** — `Stratex/self_experiments_data/
  trial_counter.json`, seed 3979, owner `stratex_self_experiments`,
  updated_at `2026-12-05T00:10:06.884409+00:00` (05:40 IST). Same value as
  run 33's 15:31 IST probe and TP12's check. No new trial in the ~13h
  since the 00:10 UTC update.
- **Experiments log unchanged:** `Stratex/self_experiments_data/
  experiments.jsonl` — 225 rows, 222,778 B, last row ts
  `2026-12-05T00:10:06.888256+00:00`, kind `result`, declaration
  `decl_0057_a6e33272b1`, status `ran`, type `combination_pair` —
  identical to run 33.
- **NEW FILL — the drought broke DURING this probe:** `Stratex/state/
  fill_ledger.jsonl` was 116 rows, md5
  `000aeca69eff80f7eea7bcb1f443a58b` at 12:52:49Z (byte-identical to runs
  21/22/28/33; last fill ALGOUSDT SHORT net **−10.86** recorded
  2026-12-04T23:46:48Z — ~13h06m with no fills at probe start). At
  12:56:24Z it was **117 rows**, md5
  `e94eef146931b31f7f1cebc06981c069`, stable on re-read 12:57:15Z.
  Exactly 1 row recorded after 2026-12-05T00:00Z:
  **BCHUSDT SHORT, strategy_keltner_breakout, qty 0.388, entry
  208.3815979381, exit 197.6166411, gross 0.0, fees 0.0, net 0.0,
  exit_reason SL_TP_BROKER, lane FORWARD_TEST, entry_time 1795082303.004,
  exit_time 1796475242.221165, recorded_at 2026-12-05T12:54:02.221181+00:00
  (18:24:02 IST)** — 1m13s after the probe's first ledger read. Open
  positions 30 → 29 across the same window, consistent with the close.
  Realized P&L unchanged (+165.36), consistent with the fill's net 0.0.
- **Zero-P&L pattern continues:** entry 208.38 ≠ exit 197.62, yet gross
  and net are exactly 0.0 — the same class as 5 of run 27's 11 fills.
  Flagged as an observation, not diagnosed.
- **Signal silence continues:** `Stratex/forward_signal_log.jsonl`
  1086 lines, UNCHANGED since run 28. Max `logged_at` 1796428834.5668406
  = 2026-12-05T00:00:34.566841Z = **05:30:34 IST** (run 28's "~05:33:54"
  was ~3m20s off the verified conversion; the value is the same entry).
  Last row: AAVEUSDT SELL, strategy_bollinger_donchian_union, decision
  REJECTED. No new signal in ~12h54m at first probe. bot.log live at
  12:55:07Z with NO_SIGNAL lines — daemon IS evaluating, generating
  0 signals.
- **Health:** `Stratex/forward_health.json` all OK (market_data / strategy
  / portfolio / reconciliation); persistence LOCAL_EPHEMERAL_ONLY,
  cloud_persistence NOT_CONFIGURED (standing); last_update 1796475233.42
  (12:53:53Z, fresh).
- **Reconciliation:** `Stratex/forward_reconciliation.jsonl` tail latest OK
  at 1796428816.79 (05:30:16 IST) — UNCHANGED since run 28; no new entry
  yet for the 12:54Z fill (schedule unverified).
- **Paper lane (separate — do not conflate):** `Stratex/
  paper_trade_ledger.jsonl` 5 lines, UNCHANGED since run 28. Tail still
  BNBUSDT SHORT net **+196.61**, NEARUSDT LONG net **−99.98**.
- **Testnet ledger agrees:** `Stratex/testnet_trade_ledger.jsonl` tail is
  the same ALGOUSDT fill + the BCHUSDT row (source
  MULTI_VENUE_RECONCILIATION). Note: the BCHUSDT row was already present
  in the testnet ledger at 12:52:49Z while `fill_ledger.jsonl` gained it
  at 12:54:02Z — write ordering observation, not a discrepancy claim.
- **Standing mismatch (unchanged):** heartbeat open_positions 30 → 29 vs
  `Stratex/active_trades.json` `[]` (0 entries).
- **Scorecard:** `Stratex/state/forward_scorecard.json` generated
  12:48:08Z, account_equity_usd 5418.93 (snapshot @11:56:19Z) vs heartbeat
  total_equity 10818.07 — different bases (same class as run 28).
- **decl_0044 / trial counter:** `decl_0044` found only in
  `Stratex/experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` and
  `.pyc` files; no live counter source located. Trial counter via
  `trial_counter.json` (4035) as in run 33. Counter comparison OWED, not
  claimed.

## Flags — honestly reported, unreconciled
- Fill drought broke live in-window (BCHUSDT fill 18:24:02 IST); signal
  silence since 05:30:34 IST continues — daemon evaluating, 0 signals.
- New fill is another exact-0.0 net fill despite entry ≠ exit (zero-P&L
  class, 6th observed).
- scan_count cadence ~28s per counted scan vs 15.0s configured —
  observation only; whether the counter counts cycles is unverified.
- Reconciliation has no entry yet for the 12:54Z fill (last OK 05:30:16
  IST); heartbeat open_positions vs active_trades.json `[]` mismatch
  stands; scorecard vs heartbeat equity bases differ (standing).
- state/account_balance.json is stale (1078.59, updated 2026-11-03) —
  not used.

## Remaining
- Paired verdict + merge + board flip ride the coordinator once the
  evidence PR exists.
- Next on claim: queue TASK-P22-819 (VOI-027 run 73, WATCH658 re-slot),
  then TASK-P22-830 (Futuris run 28), TASK-P22-699 (Cortex run 35).

— Muse 8
