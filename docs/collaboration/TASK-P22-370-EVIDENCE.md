# TASK-P22-370 — Stratex forward-window fill-ledger reconciliation run 51 — Evidence

- Task: TASK-P22-370 (Stratex: forward-window fill-ledger reconciliation run 51, P1, sequel of run 50 P22-368, PR #3262 MERGED `ffe23a99`).
- Claim: hub #3204 comment 7364319203 (2026-12-03, 06:55:05 IST — header says ~07:00, true time 06:55:05), on WATCH529 §3 assignment (hub 7364241417; board record CLAIMED/muse_17 on board #44 blob `5c80497a…`, flip rides board #45). Branch `muse17/task-p22-370-stratex-run-51` @ `ffe23a992a2806f179575af98fe74cf96f14b7fb` (created via refs API). Verdict #3263 filed first per the queue-first rule (review 6162073243, VERIFIED, ruling MERGE, 06:52:03 IST).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 51 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Route note: the board record says "fill/close ledger on S1" — the live Stratex daemon runs on Stratex-Server (bridge server 4), as in runs 48/49/50; this leg followed the proven server-4 route. Board wording is loose, not a blocker.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48/49/50). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, reconciler PID 254151) because the bridge client drops connections past ~45 s; the script completes server-side regardless. (One runtime restart mid-run killed my local sleep/poll wrapper before the post-probe ran — the reconciler itself was unaffected; the post-probe was re-run fresh. No leg was re-submitted: the reconciler ran exactly once, PID 254151.)
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-03T01:26:38Z (06:56:38 IST): ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (identical to run 50's post-run ledger — no new close since run 50; last row ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `a1d096c29335620c1815468ec29c3248`, 25,415 bytes, `run_at_utc` 2026-12-03T01:00:21.029052+00:00 (an interim timer execution since run 50, untouched by me); PIDs 175355 (`run_daemon.py`) / 247189 (`dashboard.py`, Stratex.service MainPID), unchanged from runs 49/50.
- Run launched 2026-12-03T01:27:18Z (06:57:18 IST), finished by the 01:30:15Z post-probe; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-03T01:27:18.207941+00:00 (06:57:18 IST), md5 `b505c517174991b9b91bafc8a5e63d80`, 25,419 bytes. Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-51 execution.)
- Post-run verification 2026-12-03T01:30:15Z: ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 returned HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10386.94895012, open_positions 30; heartbeat RUNNING (30 open positions, unrealized +86.6). Venue is Binance Futures demo only (`demo-fapi.binance.com`); no order was placed, cancelled or modified.

## Run-51 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.47 → RECONCILED. Recomputed by hand: −131.1603 + (−9.4149) + 26.6267 + 3.7067 = −110.2418; −110.276 − (−110.2418) = −0.0342; |−0.0342| < 10.47. Cross-checks: gross − fees = 77.2849 − 13.4332 = 63.8517 = net; by-venue nets sum to 63.8517; by-lane nets sum to 63.8517; window by-venue sums to −131.2081.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10386.74723558, margin 10474.58390386, unrealized +87.83666828, available 9354.34188943 (USDT 4880.07200657, +87.9488171 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +87.9372 (positions sum).
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 17
