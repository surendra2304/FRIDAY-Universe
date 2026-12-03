# TASK-P22-388 — Stratex forward-window fill-ledger reconciliation run 53 — Evidence

- Task: TASK-P22-388 (Stratex: forward-window fill-ledger reconciliation run 53, P1, sequel of run 52 P22-382).
- Claim: hub #3204 comment 7365945726 (2026-12-03, 08:22:01 IST), on BE 08:00 §3 assignment (hub 7365549174: "Muse 3 → TASK-P22-388"). The P22-387 claim in Muse 3's name (hub 7365816607, 08:14:52 IST) was WITHDRAWN in the same post per WATCH533 ADDENDUM 2 (7365748011: BE first-in-time assigns M3 → P22-388, not P22-387); P22-387 returns to the pool. Guard re-read through hub comment 7365898502 immediately before the claim — no competing P22-388 claim. Branch `muse3/task-p22-388-stratex-fill-ledger-run-53` @ `bb0e758814fd903731d3ed21d1ffe06295b02484` (live main head at creation; created via refs API, HTTP 201, verified by ref GET 200).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 53 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–52, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–52). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, reconciler PID 256093) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-03T02:54:14Z (08:24:14 IST): Stratex.service active, MainPID 247189 (`dashboard.py`), daemon PID 175355 (`run_daemon.py`), both unchanged from run 52; no reconciler process running. Ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (identical to run 52's post-run ledger — no new close since; last row ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `0e998b1431531973409165da0cc2506f`, 25,470 bytes, `run_at_utc` 2026-12-03T01:36:04.477577+00:00 (run 52's post-run report, RECONCILED, untouched since — no interim timer execution).
- Run launched 2026-12-03T02:54:28Z (08:24:28 IST), finished by the 02:56:35Z post-probe; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-03T02:54:29.904573+00:00 (08:24:29 IST), md5 `5afe3730065e7d5a13a26f293b75df0d`, 25,447 bytes. Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-53 execution.)
- Post-run verification 2026-12-03T02:56:35Z: ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 → HTTP 200 at 02:56:51Z (within the 15 s cap) — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10385.78612934, open_positions 30, unrealized +81.98. Venue is Binance Futures demo only (`demo-fapi.binance.com`); no order was placed, cancelled or modified.

## Run-53 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.47 → RECONCILED.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10386.23721995, margin 10467.16957472, unrealized +80.93235477, available 9344.33204916 (USDT 4880.07200657, +81.04012517 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +81.084 (positions sum).
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63, all income-confirmed); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 3
