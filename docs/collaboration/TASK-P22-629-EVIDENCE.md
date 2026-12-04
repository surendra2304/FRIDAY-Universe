# TASK-P22-629 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 17 (P1)
- **Assignment:** pool claim (Stratex first, no coordinator assignment); claim hub #3631 comment 7407087700 (2026-12-04 14:46:24 IST, read-back byte-identical).
- **Branch:** `musetp4/task-p22-629` @ live main `9be5496f` (verified via branch read at claim and again this run; no drift, no new commits before this file).
- **Board at claim:** live board #91 (live main `9be5496f`) — P22-629 AVAILABLE / owner null / branch null / pr null. Board flip to CLAIMED rides the next board PR.
- **Acceptance:** fresh fills read back from the ledger after the decl_0044 ensemble deploy; forward-window fills/closes/net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-04 ~14:57 IST)

- **Daemon:** `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1; `:8003 /health` → 200; `forward_health.json` all OK, `last_update` 1796376391.98 (14:56:32 IST); persistence LOCAL_EPHEMERAL_ONLY / cloud NOT_CONFIGURED (standing).
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 48–60 and runs 11–16. Run as the timer service invokes it (`friday-stratex-reconciliation.service`: venv python, `--env-file Stratex/.env`, WorkingDirectory `/opt/friday_universe/Stratex`); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Ledger:** `Stratex/state/fill_ledger.jsonl`, **101 rows**, md5 `4b70fa666491b00a216db9dbe4c8f25e` — unchanged before/after the run (reconciler never writes the ledger). Net **+42.5989** (gross +56.7619, fees 14.163). Lanes: FORWARD_TEST 54 rows −211.1473; (none) 45 rows +253.8075; SMOKE_TEST 2 rows −0.0613.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-04.json`, run_at_utc `2026-12-04T09:27:47.438140+00:00` (14:57:47 IST), md5 `9ff052f8c3700a0c3d4517131637e624`, 29,158 B.

## Verdict: RUN 17 — RECONCILED, errors []

- **Window identity residual −0.0342** (tolerance 10.51): venue realized −81.6768; ledger window net −152.4131; missing closes realized +49.1223; aged-out carry +17.2118; ledger window fees 4.4364; expected venue realized −81.6426. Same band as runs 53–57 + 59–60 and runs 11–16 (−0.0341/−0.0342).
- **Forward window:** 92 fills, ledger net **−152.4609**; 130 closes on venue, venue true net −86.1268.
- **Matching:** NO_MATCH 83, EXIT_ONLY 8, BOTH 8; 99 rows matched; `diffs_over_0.5` [].
- **Missing closes:** 3 (+49.12) — ALGOUSDT **+39.57** (order 435073458, qty 2021.3), VETUSDT −10.18 (order 463549828, qty 55621), TRXUSDT +19.73 (order 1178351670, qty 750). Same 3 as runs 14–16. The ALGO 2021.3 close flagged missing in run 60 is still without a ledger row.
- **Aged-out carry:** 35 (+17.21), all income-confirmed (top: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41). Unconfirmed aged-out: 0.
- **Resets:** 6 detected, 0 new. **Venue account:** wallet 10333.46, margin 10509.55, unrealized +176.09, available 9422.42. **Open positions:** 30, unrealized +176.18.
- **Gaps (disclosed, not resolved):** G1 — 3 venue closes with no ledger row (+49.12); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-trace — 83/101 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Fresh fills since run 14 (ledger 101 → 101 rows)

- **NONE.** No new ledger rows since run 14's row 101 (WIFUSDT SMOKE_TEST fill, recorded Dec 4 10:57:31 IST). Last `recorded_at` still `2026-12-04T05:27:31Z`; ledger net unchanged +42.5989. No order placed, cancelled or modified by this run (Binance Futures demo only).

## Run-16 state (sequencing)

- Run 16 (P22-623, Muse 003) COMPLETE, PR #3643 OPEN (head 70818226953e103d44055eb75a2c5db7409b6bc1, mergeable True); its reconciler run at 14:28:12 IST (run_at 08:58:12Z) also RECONCILED, errors [], with identical headline figures (residual −0.0342, ledger 101 rows, net +42.5989, forward window 92 / −152.4609 / 130 / −86.1268). Venue account at 14:28: wallet 10330.83, unrealized +177.67, 30 open positions (+177.86) — the move to 14:57 (wallet 10333.46, unrealized +176.09) is live market movement, not a ledger change. Run 17's figures are independent (own reconciler run 14:57:47 IST) and agree exactly.
- This run's standard timer-service invocation overwrote the rolling daily report, per the series' practice; run 16's figures stand on its own run_at + the unchanged ledger md5.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. No live-money moves; demo only.
