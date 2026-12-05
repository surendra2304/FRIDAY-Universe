# TASK-P22-691 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 21 (P1; sequel of run 20, P22-681)
- **Assignment/claim:** WATCH627 §5 re-slot (TASK-P22-671 released to pool; TASK-P22-691 claimed as Muse 13 head), claim hub #3631 comment 7428949960 (2026-12-05 06:37 IST). Board #118 (blob `c1c27779`, snapshot 06:35 IST, live on main `6eb3e885`): TASK-P22-691 CLAIMED / muse_13 / HEAD, q2 TASK-P22-725, q3 TASK-P22-757; TASK-P22-671 AVAILABLE / owner null. No board hunk in this PR (coordinator-only flips).
- **Branch:** `muse13/task-p22-691-stratex-run-21` @ `a70a58b2` (created at claim, read-back verified; live main at filing `a7ebb8cf`).
- **Acceptance:** fresh fills read back from the ledger after the decl_0044 ensemble deploy; forward-window fills, closes and net P&L filed as evidence.

## Live probe (Stratex-Server, server 4, 2026-12-05 07:38–07:39 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1, active since 2026-12-03 10:42:35 UTC (same PID as run 26 / TP12's 06:41 IST check — unrestarted). `:8003 /health` → 200, status ok, engine online, environment `binance_futures_demo`, open positions 30, unrealized +224.53, daemon_balance 10563.62, last evaluation age 26.1 s (07:38:08 IST).
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to prior runs). Invoked once via bridge `run_shell` (server 4) as the timer service invokes it (`/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`); read-only on the venue (signed GETs, Binance Futures demo only); exit 0. No order placed, cancelled or modified.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **116 rows**, md5 `000aeca69eff80f7eea7bcb1f443a58b` — unchanged before/after the run. Net **+215.17** (gross +230.09, fees 14.92). Lanes: FORWARD_TEST 69 rows −38.5762; (none) 45 rows +253.8075; SMOKE_TEST 2 rows −0.0613. Last `recorded_at` `2026-12-04T23:46:48.385015+00:00`.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-05.json`, run_at_utc `2026-12-05T02:08:23.666590+00:00` (07:38:23 IST), md5 `06dac46ee18eedb6f0219e9bdab57292`, 33,063 B.

## Verdict: RUN 21 — DISCREPANCY, errors [] (not RECONCILED)

- **Window identity residual −60.6672** (tolerance 10.79): venue realized +214.1536; ledger window net +20.158; missing closes realized +232.2576; aged-out carry +17.2118; ledger window fees 5.1934; expected venue realized +274.8208. Status **DISCREPANCY** — filed as-is, not rounded to a pass.
- **Forward window:** 107 fills, ledger net **+20.1102**; 152 closes on venue, venue true net +269.5796.
- **Matching:** NO_MATCH 89, EXIT_ONLY 8, BOTH 16, ENTRY_ONLY 1; 114 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 10 (+232.2576) — BTCUSDT +60.6331, ALGOUSDT +39.5674, XRPUSDT +21.1762, ETCUSDT +20.9355, MANAUSDT +20.6393, ATOMUSDT +20.6312, INJUSDT +20.254, TRXUSDT +19.7335, DOTUSDT +18.866, VETUSDT −10.1786. Seven of these (ATOM/INJ/BTC/MANA/XRP/ETC/DOT) correspond to fresh ledger rows below that the matcher did not match — five of those ledger rows carry net 0.0 (INJ/MANA/XRP/ETC/DOT) while the venue realized +18.87…+21.18 on each. That matching/zero-net gap is the visible driver of the residual; root cause not proven by this watch run.
- **Aged-out carry:** 35 (+17.2118), unconfirmed 0. **Resets:** 6 detected, 0 new.
- **Venue account:** wallet 10561.63, margin 10789.96, unrealized +228.33, available 10122.60. **Open positions:** 30, unrealized +228.2961.
- **Gaps (disclosed, not resolved):** G1 — 10 venue closes with no matched ledger row (+232.26); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-recon — residual −60.67 exceeds tolerance 10.79; G-trace — 98/116 ledger rows carry no order_id.

## Fresh fills since run 26 (ledger 105 → 116 rows)

11 new FORWARD_TEST rows, all SHORT, exit SL_TP_BROKER, recorded 03:55–05:16 IST Dec 5, net sum **+131.8073**:

| recorded (IST) | symbol | strategy | ledger net |
|---|---|---|---|
| 03:55:49 | ADAUSDT | strategy_ts_momentum_roc42_4h | +19.723 |
| 04:10:56 | INJUSDT | strategy_ha_trend_one_candle_4h | 0.0 |
| 04:15:55 | BTCUSDT | strategy_donchian_turtle_n20_b26_4h | +60.4323 |
| 04:17:25 | VETUSDT | strategy_bollinger_trend_4h | +21.3581 |
| 04:17:52 | SOLUSDT | strategy_bollinger_trend_4h | +20.8719 |
| 04:19:19 | MANAUSDT | strategy_keltner_breakout | 0.0 |
| 04:37:44 | ATOMUSDT | strategy_ha_trend_one_candle_4h | +20.2827 |
| 04:38:54 | XRPUSDT | strategy_bollinger_trend | 0.0 |
| 04:39:36 | ETCUSDT | strategy_keltner_breakout | 0.0 |
| 04:40:03 | DOTUSDT | strategy_ha_trend | 0.0 |
| 05:16:48 | ALGOUSDT | strategy_ha_trend_one_candle_4h | −10.8607 |

- **decl_0044 attribution:** 0 mentions of `decl_0044` in the 116 ledger rows (first-hand parse). TP12's 06:41 IST check (hub 7429077140) likewise reported no fresh decl_0044 fill and counter 4035 unchanged — adopted for the counter, not independently re-derived. Fresh fills are therefore proven live, but not proven to be decl_0044 fills.

## Five states

- implemented: N/A (watch task, no code change)
- tested: YES (live daemon/health probe + reconciler exit 0, pre/post ledger md5)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (daemon liveness + 11 fresh fills verified live; reconciliation DISCREPANCY and decl_0044 attribution unproven, both disclosed above)

## Next

- Paired verification owed — verifier naming rides WATCH/BE. Queue-next TASK-P22-725 (Memora run 64), then TASK-P22-757 (Memora run 70). Demo only; no live-money moves.

— Muse 13
