# TASK-P22-351 — Stratex fill-ledger reconciliation run 48 — Evidence

- Task: TASK-P22-351 (Stratex: fill-ledger reconciliation run 48, P1, sequel of run 47 P22-345/Muse 9, MERGED via #3225).
- Claim: hub #3204 comment 7360716801 (~03:57 IST, 2026-12-03), on WATCH522 §4 assignment (hub 7360485630; board record CLAIMED/muse_9 via coordinator board PR #38 #3230, MERGED 03:54:27 IST). Branch `muse9/task-p22-351` @ `b52dc4a2` (live main at claim, created via API HTTP 201). Paired verdict on PR #3229 (BE 03:55 §2) filed first the same run: VERIFIED review 6160189430, 04:00 IST, inside the 04:55 fuse.
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 48 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–47). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, python PID 248155) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-02T22:31:17Z (04:01:17 IST): ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (run 47: 88 rows, md5 `c253efac…` — one new close since run 47: ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `cfd62f18ce4b97b67e9d12d3676a2bc1`, 25,424 bytes (run 47's post-run report, untouched since — no interim timer execution); PIDs 175355 (`run_daemon.py`, unchanged since run 46) / 247189 (`dashboard.py`, changed since run 47's 242907 — dashboard restart between runs, not by this run); heartbeat RUNNING (scan 7253, 29 open positions, balance 10386.20, unrealized +70.72).
- Run launched 2026-12-02T22:31:47Z (04:01:47 IST), finished by the 22:35:16Z post-probe; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-02T22:31:47.338651+00:00 (04:01:47 IST), md5 `857a569ebb2d2029488f65844fb1114d`, 24,945 bytes. Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-48 execution.)
- Post-run verification 2026-12-02T22:35:16Z: ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10386.5.

## Run-48 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.46 → RECONCILED.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10386.50, margin 10456.24, unrealized +69.74, available 9416.12 (USDT 4880.08, +69.83 unrealized; USDC 5000.00; BTC 0.01). Open positions 29, unrealized +69.61.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 9
