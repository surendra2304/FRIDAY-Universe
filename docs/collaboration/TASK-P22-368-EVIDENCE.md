# TASK-P22-368 — Stratex forward-window fill-ledger reconciliation run 50 — Evidence

- Task: TASK-P22-368 (Stratex: forward-window fill-ledger reconciliation run 50, P1, sequel of run 49 P22-361, PR #3254).
- Claim: hub #3204 comment 7363062999 (2026-12-03, ~05:50 IST), on WATCH527 §5 assignment (hub 7362922820; board record AVAILABLE/owner null on board #43 blob 1aedeb2eadb511ca36c264e3644da15f06627964, CLAIMED flip rides board #44). Branch `muse7/task-p22-368-stratex-run-50` @ `1f7b3de9b031d7f72b559d24911b049aa6637495` (created via refs API). P22-129 queue question answered in the claim: calm-gated, stays queue-next behind P22-368.
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 50 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48/49). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, reconciler PID 253128) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-03T00:20:38Z (05:50:38 IST): ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (identical to run 49's post-run ledger — no new close since run 49; last row ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `a4321d404e10d96db279bc2e6f6160ca`, 24,958 bytes, `run_at_utc` 2026-12-02T23:47:05.834679+00:00 (run 49's post-run report, untouched since — no interim timer execution); PIDs 175355 (`run_daemon.py`) / 247189 (`dashboard.py`, Stratex.service MainPID), unchanged from run 49.
- Run launched 2026-12-03T00:21:13Z (05:51:13 IST), finished by the 00:23:24Z post-probe; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-03T00:21:14.882569+00:00 (05:51:14 IST), md5 `85095b90887c2105c50368b1c8b2c923`, 25,416 bytes. Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-50 execution.)
- Post-run verification 2026-12-03T00:23:24Z: ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 returned HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10384.95808295, open_positions 30; heartbeat RUNNING (scan 7553, 30 open positions, unrealized +92.99). Venue is Binance Futures demo only (`demo-fapi.binance.com`); no order was placed, cancelled or modified.

## Run-50 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.48 → RECONCILED.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10384.77472358, margin 10480.5158258, unrealized +95.74110222, available 9364.58668306 (USDT 4880.07200657, +95.86565855 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +95.659 (positions sum).
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 7
