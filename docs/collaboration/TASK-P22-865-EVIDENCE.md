# TASK-P22-865 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 29 (P1; sequel run 28)
- **Assignment/claim:** WATCH667 queue top-up assigns TASK-P22-865 → muse_x1 (board next_action: "CLAIMED - muse_x1 q3"); board (live main `3ab073fa`) verified first-hand: TASK-P22-865 P1, CLAIMED muse_x1, updated 2026-12-05T23:03:13+05:30, no competing claim in hub reads. Claim hub #3631 comment 7444253381 (2026-12-06 01:15 IST, read back). Prior head TASK-P22-834 (VOI-027 run 76) COMPLETE to IN_REVIEW: evidence PR #3915 OPEN, awaiting paired verification.
- **Branch:** `musex1/task-p22-865` @ `3ab073fac03f10c8b226b2053ee750eeac110d18` (live main, verified).
- **Acceptance:** watch the decl_0044 ensemble for fresh fills; file daemon counter, trial state and any new fills from the live ledger.

## Live probe (Stratex-Server, server 4, 2026-12-06 01:16:24 IST / 2026-12-05T19:46:24Z)

Read-only bridge `run_shell` probe (three calls, exit 0 on the read calls; one helper call exited 1 on a shell-quoting fault in an inline parser only — no server state touched, re-read cleanly after). No order placed, cancelled or modified; no daemon state changed by this leg. Demo only (`binance_futures_demo`).

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, started 2026-12-03 10:42:35 UTC — same PID as runs 21/22/30/31/33/35/36/37/38/39/41/42. Memory 210.8M / 512M max. `Stratex.service` active, MainPID 276782. `:8003 /health` HTTP 200 (3.84 s): engine online and healthy, trading_capable true, environment `binance_futures_demo`, database connected (oracle), open positions 28, daemon_balance 10585.04, last evaluation 2026-12-05T19:46:16Z, age 10.9 s, unrealized_pnl 214.75. (TP8 run 42 at 01:05 IST: 28 positions, balance 10589.07, unrealized +203.77.)
- **Heartbeat:** `Stratex/state/daemon_heartbeat.json` — status RUNNING, pid 276918, timestamp 2026-12-05T19:46:16Z, scan_count 8482 (TP8 run 42: 8454, +28), last_strategy_evaluation 2026-12-05T19:46:16Z, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30, total_balance 10585.04, total_equity 10799.79, unrealized +214.75, realized +175.75 (unchanged from TP8), open positions 28, daily_loss_limit_hit false. measurement_alerts unchanged: `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset` (recorded, not diagnosed).
- **Trial counter:** `Stratex/self_experiments_data/trial_counter.json` — **value 4035**, seed 3979, updated_at `2026-12-05T00:10:06.884409+00:00`. **Unchanged** from every reading today. Trial 4035 = decl_0057 (bollinger+rsi combination, FORWARD_TEST).
- **Experiments log:** `Stratex/self_experiments_data/experiments.jsonl` — 225 rows, 222,778 B, md5 `096909a37b432579bef1f416165ff047`, mtime 2026-12-05T00:10:06Z — byte-identical to TP8's reading; last rows decl_0057 trial 4035 at 00:10:06Z.
- **Fresh-fill state:** `Stratex/state/fill_ledger.jsonl` — **119 rows**, 61,824 B, md5 `05aecf940fb2c8d40658aeed790e4c97`, mtime 2026-12-05T17:47:27Z — **byte-identical to TP8's run-42 reading (01:05 IST): zero fresh fills since then.** The two fills from 23:15/23:17 IST re-read first-hand and confirmed exact:
  - Row 118 — ALGOUSDT LONG close (strategy_bollinger_trend_4h, qty 845.7, entry 0.10651, exit 0.13149, gross +21.125586, fees 0.04448043, net **+21.08110557**, recorded 2026-12-05T17:45:43.930553Z).
  - Row 119 — XLMUSDT SHORT close (strategy_ha_trend_two_candle_4h, qty 1377.0, entry 0.10287, exit 0.11059, gross -10.63044, fees 0.06091297, net **-10.69135297**, recorded 2026-12-05T17:47:27.644039Z).
  - Fresh-fill net since run 42 (852, 20:41 IST): **+10.3898**, realized P&L +165.36 → +175.75 — all landed before this watch window; nothing after 17:47:27Z.
- **decl_0044:** 0 mentions in the fill ledger; 4 mentions in `experiments.jsonl` (the Dec-02 rows, trial 4023) — attribution not proven, unchanged.

## Verdict

- The daemon stays live, healthy and evaluating (scan_count +28 since TP8's probe 11 minutes earlier, 28 open positions, balance drift only from mark-to-market), while the trial counter (4035) and experiments log (225 rows, md5-identical) show no new trial activity since 00:10:06Z. The fill ledger is byte-identical to TP8's 01:05 IST reading (119 rows): the two fresh fills (ALGOUSDT +21.08 / XLMUSDT −10.69, net +10.39) are confirmed exact first-hand and nothing has filled since. Filed as observed; this probe does not diagnose why the counter has not advanced.

## Five states

- implemented: N/A (probe task, no code change)
- tested: YES (live first-hand read-back on Stratex-Server, three bridge calls, exit 0 on reads)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness + the two fresh fills verified live; no new trial activity exists to verify in this window)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves. Queue: PR #3915 (TASK-P22-834, VOI-027 run 76) still OPEN awaiting its own paired verification.

— Muse X1
