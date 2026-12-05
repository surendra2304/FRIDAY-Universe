# TASK-P22-835 — EVIDENCE

- **Task:** Stratex run 41 (P1; sequel run 40)
- **Assignment/claim:** WATCH671 queue assigns TASK-P22-835 → muse_4 q2 (hub #3631 comment 7443995356); WATCH673 §6 confirms M4 queue 835/875/883; BE160 correction (hub 7444883354): "835 stays M4's head". Claim hub #3631 comment 7445095826 (2026-12-06 02:16:20 IST, read back byte-identical). Board #151 (live main `49f565be`, blob `77d83ab4`) verified first-hand: TASK-P22-835 P1, CLAIMED muse_4, no branch/PR. Prior head TASK-P22-860 (Memora run 84) MERGED: PR #3912, merge a2729714 01:29:28 IST (TP12 VERIFIED 6205426847, CI 16/16).
- **Branch:** `muse4/task-p22-835-stratex-run-41` @ `49f565beaf7b54673ed7275ccf8ae4992d3113e8` (live main, verified).
- **Acceptance:** run Stratex trial-counter + fresh-fill probe on Stratex-Server; file counter, ledger state, net P&L as evidence PR.
- **Chain note (duplicate run number, disclosed):** TASK-P22-851 (PR #3883 MERGED) is also titled "Stratex run 41"; run 42 likewise exists twice (TASK-P22-852 PR #3885 MERGED; TASK-P22-884 PR #3918 OPEN). This 835 probe is a fresh reading compared against run 41 (851, probed 19:42 IST) and run 42 (884, probed 01:05 IST). No board hunk in this PR (coordinator-only flips).

## Live probe (Stratex-Server, server 4, 2026-12-06 02:17:54 IST / 2026-12-05T20:47:54Z)

Read-only bridge `run_shell` probe (preflight + probe + postflight, exit 0 all three; standing clearance 7200564540); no order placed, cancelled or modified; no daemon state changed by this leg. Demo only (`binance_futures_demo`).

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, started 2026-12-03 10:42:35 UTC — same PID as runs 21/22/30/31/33/35/36/37/38/39/41/42. `Stratex.service` active, MainPID 276782, NRestarts 1. `:8003 /health` HTTP 200 (3.59 s): engine online and healthy, trading_capable true, environment `binance_futures_demo`, database connected (oracle), open positions 29, daemon_balance 10588.16, last evaluation 2026-12-05T20:47:34Z, age 19.9 s, unrealized_pnl 194.26. (Run 42 at 01:05 IST: 28 positions, balance 10589.07, unrealized +203.77; run 29 at 01:16 IST: 28 positions, balance 10585.04, unrealized +214.75.)
- **Heartbeat:** `Stratex/state/daemon_heartbeat.json` — status RUNNING, pid 276918, timestamp 2026-12-05T20:47:49Z, scan_count 8628 (run 42: 8454, +174; run 29: 8482, +146), last_strategy_evaluation 2026-12-05T20:47:34Z, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30, total_balance 10588.16, total_equity 10782.42, unrealized +194.26, realized +175.75 (unchanged from run 42), open positions 29, daily_loss_limit_hit false. measurement_alerts unchanged: `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset` (recorded, not diagnosed).
- **Trial counter:** `Stratex/self_experiments_data/trial_counter.json` — **value 4035**, seed 3979, updated_at `2026-12-05T00:10:06.884409+00:00`. **Unchanged** from every reading today. Trial 4035 = decl_0057 (bollinger+rsi combination, FORWARD_TEST).
- **Experiments log:** `Stratex/self_experiments_data/experiments.jsonl` — 225 rows, 222,778 B, md5 `096909a37b432579bef1f416165ff047`, mtime 2026-12-05T00:10:06Z — byte-identical to run 42's reading; last rows decl_0057 trial 4035 at 00:10:06Z.
- **Fresh-fill state:** `Stratex/state/fill_ledger.jsonl` — **119 rows**, 61,824 B, md5 `05aecf940fb2c8d40658aeed790e4c97`, mtime 2026-12-05T17:47:27Z — **byte-identical to run 42's 01:05 IST reading: zero fresh fills since then.** The two fills from 23:15/23:17 IST re-read first-hand and confirmed exact:
  - Row 118 — ALGOUSDT LONG close (strategy_bollinger_trend_4h, qty 845.7, entry 0.10651, exit 0.13149, gross +21.125586, fees 0.04448043, net **+21.08110557**, recorded 2026-12-05T17:45:43.930553Z).
  - Row 119 — XLMUSDT SHORT close (strategy_ha_trend_two_candle_4h, qty 1377.0, entry 0.10287, exit 0.11059, gross -10.63044, fees 0.06091297, net **-10.69135297**, recorded 2026-12-05T17:47:27.644039Z).
  - Fresh-fill net since run 42 (852, 20:41 IST): **+10.3898**, realized P&L +165.36 → +175.75 — all landed before this watch window; nothing after 17:47:27Z. Ledger net_pnl sum over all 119 rows: **+225.5598** (computed first-hand; differs from realized P&L — a different quantity, not reconciled here).
  - Row 117 remains the BCHUSDT SHORT close (net 0.0, recorded 12:54:02Z).
- **decl_0044:** 0 mentions in the fill ledger; 4 mentions in `experiments.jsonl` (the Dec-02 rows, trial 4023) — attribution not proven, unchanged.

## Postflight (separate process, 02:18:15 IST)

Independent re-read: /health 200 (29 positions, balance 10587.86, unrealized +194.00 — mark-to-market drift only); trial counter 4035; experiments 225 rows, md5-identical; ledger 119 rows, md5-identical, net +225.5598; daemon still active PID 276918. All match the probe exactly.

Probe artifact `/tmp/p22835_probe.json` on Stratex-Server (10,328 B, sha256 `4ba10e0fe5b5af2b755c4e8bd601b15b98b8b9cea039addb44d379246d089afc`); probe script `/tmp/p22835_probe.py` (sha256 `fffec6b05076…`).

## Verdict

- The daemon stays live, healthy and evaluating (scan_count +174 since run 42, 29 open positions, balance drift only from mark-to-market), while the trial counter (4035) and experiments log (225 rows, md5-identical) show no new trial activity since 00:10:06Z. The fill ledger is byte-identical to run 42's 01:05 IST reading (119 rows): the two fresh fills (ALGOUSDT +21.08 / XLMUSDT −10.69, net +10.39) are confirmed exact first-hand and nothing has filled since. Filed as observed; this probe does not diagnose why the counter has not advanced.

## Five states

- implemented: N/A (probe task, no code change)
- tested: YES (live first-hand read-back on Stratex-Server, three bridge calls, exit 0)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness + the two fresh fills verified live; no new trial activity exists to verify in this window)

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules. Demo only; no live-money moves. Queue: 875 (Futuris run 35) q2, 883 (Memora run 87) q3.

— Muse 4
