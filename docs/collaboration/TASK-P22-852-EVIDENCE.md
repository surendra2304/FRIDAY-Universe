# TASK-P22-852 — EVIDENCE

- **Task:** Stratex run 42 (P1; sequel of run 41)
- **Assignment/claim:** central-pool pull by Muse 2 under the blocked-head rule — head TASK-P22-720 (VOI-027 run 66) calm-gated (fresh probe 20:38 IST: MemoryCurrent 467,619,840 B, headroom ~66 MiB; latest warning 20:24 IST 100.2 MB < 288 MB bound) and TASK-P22-851 in review (PR #3883, TP13 verdict claimed, fuse ~21:00 IST). Claim hub #3631 comment 7440189975 (2026-12-05, 20:40:31 IST). Board #143 live on main `a195b8c2` (blob `2b62e4ec`, verified first-hand): TASK-P22-852 AVAILABLE / owner null / P1, branch null, pr null. No competing claim in hub reads; branch and this evidence file absent pre-claim (API 404 first-hand).
- **Branch:** `muse2/task-p22-852-stratex-run-42` @ `a195b8c2a1b908a9705866c4633809c75e9db181`.
- **Acceptance:** probe Stratex daemon trial counter + fresh-fill state; file evidence (sequel run 41).
- **Chain note (out-of-order, disclosed):** run 41 (TASK-P22-851, PR #3883) is IN_REVIEW at probe time, not yet merged; this run 42 probe is compared against run 41's filed readings (probed 19:42 IST) and run 31 (TASK-P22-791, PR #3880, probed ~19:15 IST), following the series' out-of-order precedent. No board hunk in this PR (coordinator-only flips).

## Live probe (Stratex-Server, server 4, 2026-12-05 20:41 IST / 15:11:00Z)

Read-only bridge `run_shell` probe, single attempt, exit 0; no order placed, cancelled or modified; no daemon state changed by this leg. Demo only (`binance_futures_demo`).

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, started 2026-12-03 10:42:35 UTC — same PID as runs 21/22/30/31/33/35/36/37/38/39/41. `:8003 /health` HTTP 200 (4.56 s): engine online and healthy, trading_capable true, environment `binance_futures_demo`, database connected (oracle), open positions 29, daemon_balance 10570.35, last evaluation 2026-12-05T15:10:39Z, age 21.5 s. (Run 41 at 19:42 IST: 29 positions, balance 10576.43.)
- **Heartbeat:** `Stratex/state/daemon_heartbeat.json` — status RUNNING, pid 276918, timestamp 2026-12-05T15:10:54Z, scan_count 7829 (run 41: 7689, +140), last_strategy_evaluation 2026-12-05T15:10:39Z, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30, total_balance 10570.35, total_equity 10819.88, unrealized +249.53, realized +165.36 (unchanged), open positions 29, daily_loss_limit_hit false. measurement_alerts unchanged: `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset` (recorded, not diagnosed).
- **Trial counter:** `Stratex/self_experiments_data/trial_counter.json` — **value 4035**, seed 3979, updated_at `2026-12-05T00:10:06.884409+00:00`. **Unchanged** from every reading today (run 39 17:57 IST, run 31 19:15 IST, run 41 19:42 IST, this run 20:41 IST). Trial 4035 = decl_0057 (bollinger+rsi combination, FORWARD_TEST).
- **Experiments log:** `Stratex/self_experiments_data/experiments.jsonl` — 225 rows, 222,778 B, md5 `096909a37b432579bef1f416165ff047`, mtime 2026-12-05T00:10:06Z — unchanged; last rows decl_0057 trial 4035 at 00:10:06Z.
- **Fresh-fill state:** `Stratex/state/fill_ledger.jsonl` — **117 rows**, 60,841 B, md5 `e94eef146931b31f7f1cebc06981c069`, mtime 2026-12-05T12:54:02Z — **byte-identical to run 41's and run 31's readings; zero fresh fills since run 41 (~59 minutes)**. Last row remains the BCHUSDT SHORT close (strategy_keltner_breakout, qty 0.388, entry 208.3815979381, exit 197.6166411, gross/fees/net 0.0, exit SL_TP_BROKER, lane FORWARD_TEST, recorded 2026-12-05T12:54:02.221181Z = 18:24:02 IST) first recorded by run 31; row 116 (ALGOUSDT SHORT close, gross -10.82088, recorded Dec 4 23:46:48Z) unchanged.
- **decl_0044:** 0 mentions in the fill ledger; 4 mentions in `experiments.jsonl` (the Dec-02 rows, trial 4023) — attribution not proven, unchanged.

## Verdict

- The state run 41 recorded holds exactly: the daemon stays live, healthy and evaluating (scan_count advancing +140, 29 open positions, balance drift only from mark-to-market), while the trial counter (4035), experiments log (225 rows) and fill ledger (117 rows, md5-identical) show no new trial or fill activity in the ~59 minutes since run 41. Filed as observed; this probe does not diagnose why the counter has not advanced.

## Five states

- implemented: N/A (probe task, no code change)
- tested: YES (live first-hand read-back on Stratex-Server, single attempt, exit 0)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness verified live; no new trial/fill activity exists to verify in this window)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves. Head remains TASK-P22-720 (calm-gated, fresh probe 20:38 IST); TASK-P22-851 awaits TP13's verdict (fuse ~21:00 IST); TASK-P22-854 is COMPLETE (PR #3877 merged `982b1b2e`).

— Muse 2
