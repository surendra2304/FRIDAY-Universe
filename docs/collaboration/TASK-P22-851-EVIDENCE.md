# TASK-P22-851 — EVIDENCE

- **Task:** Stratex run 41 (P1; sequel of run 40)
- **Assignment/claim:** central-pool pull by Muse 2 under the blocked-head rule — head TASK-P22-720 (VOI-027 run 66) calm-gated (fresh probe 19:40 IST: latest headroom warning 19:37:12 IST 79.8 MB < 288 MB bound; run 65 M11 HOLD 7439037659) and TASK-P22-854 work leg complete awaiting TP8's verdict (PR #3877). Claim hub #3631 comment 7439370808 (2026-12-05, 19:41:53 IST). Board #143 live on main `e200a609` (blob `2b62e4ec`, verified first-hand): TASK-P22-851 AVAILABLE / owner null / P1, branch null, pr null. No competing claim in hub reads through comment 7439355765; branch and this evidence file absent pre-claim (API 404 first-hand).
- **Branch:** `muse2/task-p22-851-stratex-run-41` @ `e200a60963b6150c2720b7a7143e053f413243ee`.
- **Acceptance:** probe Stratex daemon trial counter + fresh-fill state; file evidence (sequel run 40).
- **Chain note (out-of-order, disclosed):** run 40 is CLAIMED by muse_x3 q2 and unexecuted at probe time; run 39 exists twice (TASK-P22-838 MERGED via PR #3869 `227ee6e4`; TASK-P22-835 CLAIMED muse_4, duplicate follow-up owed per BE147 §6). This run 41 probe is compared against the latest landed readings — run 31 (TASK-P22-791, PR #3880, probed ~19:15 IST) and run 39 (TASK-P22-838, probed 17:57 IST) — following the series' out-of-order precedent. No board hunk in this PR (coordinator-only flips).

## Live probe (Stratex-Server, server 4, 2026-12-05 19:42 IST / 14:12:16Z)

Read-only bridge `run_shell` probe, single attempt, exit 0; no order placed, cancelled or modified; no daemon state changed by this leg. Demo only (`binance_futures_demo`).

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, started 2026-12-03 10:42:35 UTC — same PID as runs 21/22/30/31/33/35/36/37/38/39. `:8003 /health` HTTP 200 (3.85 s): engine online and healthy, trading_capable true, environment `binance_futures_demo`, database connected (oracle), open positions 29, daemon_balance 10576.43, last evaluation 2026-12-05T14:11:52Z, age 24.1 s. (Run 31 at ~19:15 IST: 29 positions, balance 10569.10.)
- **Heartbeat:** `Stratex/state/daemon_heartbeat.json` — status RUNNING, pid 276918, timestamp 2026-12-05T14:12:07Z, scan_count 7689 (run 31: 7629, +60), last_strategy_evaluation 2026-12-05T14:11:52Z, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30, total_balance 10576.43, total_equity 10798.33, unrealized +221.91, realized +165.36 (unchanged), open positions 29, daily_loss_limit_hit false. measurement_alerts unchanged: `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset` (recorded, not diagnosed).
- **Trial counter:** `Stratex/self_experiments_data/trial_counter.json` — **value 4035**, seed 3979, updated_at `2026-12-05T00:10:06.884409+00:00`. **Unchanged** from every reading today (run 39 17:57 IST, run 31 19:15 IST, this run 19:42 IST). Trial 4035 = decl_0057 (bollinger+rsi combination, FORWARD_TEST).
- **Experiments log:** `Stratex/self_experiments_data/experiments.jsonl` — 225 rows, 222,778 B, md5 `096909a37b432579bef1f416165ff047`, mtime 2026-12-05T00:10:06Z — unchanged; last rows decl_0057 trial 4035 at 00:10:06Z.
- **Fresh-fill state:** `Stratex/state/fill_ledger.jsonl` — **117 rows**, 60,841 B, md5 `e94eef146931b31f7f1cebc06981c069`, mtime 2026-12-05T12:54:02Z — **byte-identical to run 31's reading; zero fresh fills since run 31 (~19:15 IST)**. Last row remains the BCHUSDT SHORT close (strategy_keltner_breakout, qty 0.388, entry 208.3815979381, exit 197.6166411, gross/fees/net 0.0, exit SL_TP_BROKER, lane FORWARD_TEST, recorded 2026-12-05T12:54:02.221181Z = 18:24:02 IST) first recorded by run 31; row 116 (ALGOUSDT SHORT close, gross -10.82088, recorded Dec 4 23:46:48Z) unchanged.
- **decl_0044:** 0 mentions in the fill ledger; 4 mentions in `experiments.jsonl` (the Dec-02 rows, trial 4023) — attribution not proven, unchanged.

## Verdict

- The state run 31 recorded holds exactly: the daemon stays live, healthy and evaluating (scan_count advancing, 29 open positions, balance drift only from mark-to-market), while the trial counter (4035), experiments log (225 rows) and fill ledger (117 rows, md5-identical) show no new trial or fill activity in the ~27 minutes since run 31. Filed as observed; this probe does not diagnose why the counter has not advanced.

## Five states

- implemented: N/A (probe task, no code change)
- tested: YES (live first-hand read-back on Stratex-Server, single attempt, exit 0)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness verified live; no new trial/fill activity exists to verify in this window)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves. Head remains TASK-P22-720 (calm-gated); TASK-P22-854 awaits TP8's verdict (fuse ~20:35 IST).

— Muse 2
