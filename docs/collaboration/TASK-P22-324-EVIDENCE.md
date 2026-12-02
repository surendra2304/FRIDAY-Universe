# TASK-P22-324 — Stratex fill-ledger reconciliation run 45 — Evidence

- Task: TASK-P22-324 (Stratex: fill-ledger reconciliation run 45, P1, sequel of run 44 P22-321/TP9).
- Claim: hub #2776 comment 7355149763 (~00:17 IST, 2026-12-03). Branch `muse4/task-p22-324` @ `e42f4da4` (live main at filing).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 45 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–44). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, PID 240661) because the bridge client drops connections past ~45 s; the run-40 precedent showed the script completes server-side regardless.
- Checkout: Stratex git `d03103c7439edd496aeb02e673b49b2b724b7474` (unchanged pre/post; same since run 40).
- Pre-run probe 00:18 IST: ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-02.json` md5 `23416b84da1fd08f065bbf20cd648909` (run-44 report, run_at 2026-12-02T17:58:26Z, RECONCILED); PIDs 175353 (`dashboard.py`) / 175355 (`run_daemon.py`); `/health` (port 8003) 200 in 3.58 s.
- Run launched 00:19:01 IST (PID 240661), finished by 00:19:45 IST; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-02T18:49:01.585094+00:00 (00:19:01 IST), mtime 18:49:45Z, md5 `701de7d3dd76d39084fadcd9dff682ca`, 25,490 bytes. Log line: `[STR-044] 2026-12-03: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-45 execution.)
- Bridge healthy this run: `get_system_info` OK (host Oracle Server 2 10.0.0.120, main `0d3e7a4e`, both Oracle servers ONLINE).
- Post-run verification 00:21–00:22 IST: ledger md5 UNCHANGED `c253efac…`, still 88 rows (the reconciler is read-only on the ledger); PIDs 175353/175355 unchanged; `/health` 200 — status ok, engine online/healthy, trading_capable true, dashboard online, database connected (Oracle), daemon_balance 10398.71, daemon_last_evaluation 18:52:00Z (age 3.1 s), open positions 30, unrealized +58.76.

## Run-45 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.46 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10398.19, margin 10458.75, unrealized +60.57, available 9337.45 (USDT 4890.83, +60.64 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +60.66.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 77/88 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
