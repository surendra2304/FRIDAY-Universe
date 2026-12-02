# TASK-P22-345 — Stratex fill-ledger reconciliation run 47 — Evidence

- Task: TASK-P22-345 (Stratex: fill-ledger reconciliation run 47, P1, sequel of run 46 P22-328/Muse 9, MERGED via #3201).
- Claim: hub #3204 comment 7358618069 (~02:29 IST, 2026-12-03), on WATCH518 §4 assignment (hub 7357891783, adopted BE 02:06 §2 hub 7358077351) answering free requests 7357481393 + 7357755753. Branch `muse9/task-p22-345` @ `7a602bee` (live main at claim, created via API HTTP 201).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 47 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–46). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, python PID 246422) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: Stratex git `8327a6c635a03267f7bd2c63a1d0a389dda0738a` (moved since run 46's `d03103c7` on landed merges/deploys; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-02T21:03:29Z (02:33:29 IST): ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646` (unchanged since run 46; last ledger row 2026-12-02T07:20:38Z); report `state/reconciliation/daily_2026-12-03.json` md5 `ebe93d5b81ae55ea34387a22e2e653f7`, 25,429 bytes (interim run at 2026-12-02T19:56:46Z, RECONCILED — service-timer execution since run 46, not this run; numbers identical to run 46 on the unchanged ledger); PIDs 175355 (`run_daemon.py`, unchanged since run 46) / 242907 (`dashboard.py`, changed since run 46's 175353 — dashboard restart between runs, not by this run); heartbeat RUNNING (scan 7009, 30 open positions); `/health` (port 8003) 200 in 3.98 s.
- Run launched 2026-12-02T21:03:58Z (02:33:58 IST), finished by the 21:06:01Z post-probe; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-02T21:03:59.675053+00:00 (02:33:59 IST), md5 `cfd62f18ce4b97b67e9d12d3676a2bc1`, 25,424 bytes. Log line: `[STR-044] 2026-12-03: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-47 execution.)
- Bridge healthy this run: `get_system_info` OK (host Oracle Server 2 10.0.0.120, both Oracle servers ONLINE).
- Post-run verification 2026-12-02T21:06:01Z: ledger md5 UNCHANGED `c253efac…`, still 88 rows (the reconciler is read-only on the ledger); PIDs 175355/242907 unchanged during the run; `/health` 200 — capabilities ok (market_data, trading_capable, trading_engine), dashboard online, database connected (Oracle), daemon_balance 10399.22.

## Run-47 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.45 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10399.58, margin 10450.16, unrealized +50.58, available 9323.18 (USDT 4890.83, +50.65 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +50.94.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 77/88 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
