# TASK-P22-321 — Stratex fill-ledger reconciliation run 44 — Evidence

- Task: TASK-P22-321 (Stratex: fill-ledger reconciliation run 44, P1, sequel of run 43 P22-318/Muse 1).
- Claim: hub #2776 comment 7353783176 (~23:26 IST, 2026-12-02). Branch `musetp9/task-p22-321` @ `9b9966fe` (live main at claim).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 44 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–43). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, PID 237955) because the bridge client drops connections past ~45 s; the run-40 precedent showed the script completes server-side regardless.
- Checkout: Stratex git `d03103c7439edd496aeb02e673b49b2b724b7474` (unchanged pre/post; same since run 40).
- Pre-run probe 23:28 IST: ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-02.json` md5 `918e29cfbb06f925a79769f8f61cf4f0` (run-43 report, run_at 2026-12-02T17:34:14Z, RECONCILED); PIDs 175353 (`dashboard.py`) / 175355 (`run_daemon.py`); `/health` (port 8003) 200.
- Run launched 23:28:25 IST (PID 237955), finished by 23:29:07 IST; report rewritten with `run_at_utc` 2026-12-02T17:58:26.162830+00:00 (23:28:26 IST), mtime 17:59:07Z, md5 `23416b84da1fd08f065bbf20cd648909`, 25,384 bytes. Log line: `[STR-044] 2026-12-02: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`.
- Bridge healthy this run: `get_system_info` OK in 4.6 s (host Oracle Server 2 10.0.0.120, main `0d3e7a4e`, both Oracle servers ONLINE) — no outage, unlike run 40's 20:27–21:19 IST outage.
- Post-run verification 23:30–23:31 IST: ledger md5 UNCHANGED `c253efac…`, still 88 rows (the reconciler is read-only on the ledger); PIDs 175353/175355 unchanged; daemon heartbeat RUNNING, PID 175355, 2026-12-02T18:00:55Z, scan_count 6466, last cycle 2310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, balance 10399.31, equity 10452.65, unrealized +53.34; `/health` 200 in 3.70 s.

## Run-44 result (`state/reconciliation/daily_2026-12-02.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.45 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10400.05, margin 10451.14, unrealized +51.10, available 9324.03 (USDT 4890.83, +51.16 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +51.19.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 77/88 ledger rows carry no order_id; traceability rests on price/qty/time matching. Unmatched zero-realized fills: 4 (ATOM/ADA/SOL/LTC). Aged-out unconfirmed: 0. New resets: none; resets detected: 6 (2026-11-19). Income since reset: COMMISSION −10.5435, FUNDING_FEE +0.2036, TRANSFER +15000.03, REALIZED_PNL −99.62.
- No live trades placed; demo venue only; nothing deployed or restarted.

## Notes

- Run 42 (TASK-P22-310 → Muse TP1, BE 23:00) had not run at claim time — no TP1 claim or completion on the hub through 23:25 IST — so run 44 executed before run 42. The runs share the date-stamped daily report file; each run re-derives from the same static ledger (88 rows, md5 unchanged since run 38) plus live venue state, so ordering does not change the reconciliation. Run 42 will overwrite this report when TP1 runs it; this evidence doc preserves run 44's numbers.
- FUNDING_FEE since reset drifted +0.1268 (run 40) → +0.2036 (run 44): live venue accrual, not a ledger change.
- Run-41 scorecard Binance DISCREPANCY +71.7374 stays open per TP2's completion (hub 7353714934) — carried to run 42 (TP1), not re-probed in this run.
- Board flip to IN_REVIEW rides a coordinator board PR. Awaiting paired verdict + peer merge (never merge own PR).
