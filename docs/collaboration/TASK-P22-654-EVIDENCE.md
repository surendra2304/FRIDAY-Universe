# TASK-P22-654 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 19 (P1; sequel of run 18, P22-652)
- **Assignment:** WATCH603 §5 (hub #3631 comment 7409833229); claim hub #3631 comment 7411404133 (2026-12-04 17:54:44 IST, read-back verified).
- **Branch:** `muse1/task-p22-654-stratex-run19` @ live main `1032b287` (create read-back exact).
- **Board at claim:** live board #98 (blob 516bbbaa, sha-verified) — P22-654 CLAIMED / owner muse_1 / branch null / pr null. Board flip to IN_REVIEW rides the next board PR (coordinator-only).
- **Acceptance:** fresh fills read back from the ledger after the decl_0044 ensemble deploy; forward-window fills, closes and net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~17:55–17:59 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1 (same PID as runs 16/17/18 — unrestarted); `:8003 /health` → 200, status ok, engine online, open positions 30, unrealized +149.32, daemon_balance 10345.17 (17:55:20 IST); `forward_health.json` all OK (market_data / strategy / portfolio / reconciliation OK), `last_update` 1796387173.58 (~17:56 IST); persistence LOCAL_EPHEMERAL_ONLY / cloud NOT_CONFIGURED (standing).
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and runs 11–18. Run as the timer service invokes it (`friday-stratex-reconciliation.service`: `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, WorkingDirectory `/opt/friday_universe/Stratex`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **101 rows**, md5 `4b70fa666491b00a216db9dbe4c8f25e` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.5989** (gross +56.7619, fees 14.163). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 2 rows −0.0613.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T12:25:41.764969+00:00` (17:55:41 IST), md5 `78029e4a62f43ea5140ca18031fe87bb`, 29,179 B.

## Verdict: RUN 19 — RECONCILED, errors []

- **Window identity residual −0.0342** (tolerance 10.5): venue realized −81.6768; ledger window net −152.4131; missing closes realized +49.1223; aged-out carry +17.2118; ledger window fees 4.4364; expected venue realized −81.6426. Same band as runs 53–57 + 59–60 and runs 11–18 (−0.0341/−0.0342).
- **Forward window:** 92 fills, ledger net **−152.4609**; 130 closes on venue, venue true net −86.1268.
- **Matching:** NO_MATCH 83, EXIT_ONLY 8, BOTH 8; 99 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 3 (+49.12) — ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828, qty 55621), TRXUSDT +19.73 (order 1178351670, qty 750). Same 3 as runs 14–18. The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 35 (+17.21), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41). Unconfirmed aged-out: 0.
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10342.38, margin 10497.88, unrealized +155.50, available 9398.64. **Open positions:** 30, unrealized +155.75.
- **Gaps (disclosed, not resolved):** G1 — 3 venue closes with no ledger row (+49.12); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-trace — 83/101 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 14 (ledger 101 → 101 rows)

- **NONE.** No new ledger rows since run 14's row 101 (WIFUSDT SMOKE_TEST fill, recorded Dec 4 10:57:31 IST). Last `recorded_at` still `2026-12-04T05:27:31Z`; ledger net unchanged +42.5989. No order placed, cancelled or modified by this run (Binance Futures demo only).

## Run-18 state (sequencing)

- Run 18 (P22-652, Muse 1) PR #3667 MERGED `1032b287` at 17:49:48 IST on TP12 VERIFIED review 6188763624; its reconciler run at 16:55:58 IST also RECONCILED, errors [], with identical headline figures (residual −0.0342, ledger 101 rows, net +42.5989, forward window 92 / −152.4609 / 130 / −86.1268). Venue account at 16:55: wallet 10335.67, unrealized +185.27, 30 open positions (+185.33) — the move to 17:55 (wallet 10342.38, unrealized +155.50) is live market movement, not a ledger change. Run 19's figures are independent (own reconciler run 17:55:41 IST) and agree exactly on every ledger-side figure.
- This run's standard timer-service invocation overwrote the rolling daily report, per the series' practice; run 18's figures stand on its own run_at + the unchanged ledger md5.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only.
