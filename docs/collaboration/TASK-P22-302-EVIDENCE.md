# TASK-P22-302 — Stratex fill-ledger reconciliation run 40 — Evidence

- Task: TASK-P22-302 (Stratex: fill-ledger reconciliation run 40, P1, sequel of run 39 P22-296/TP11).
- Claim: hub #2776 comment 7349380966 (~20:25 IST, 2026-12-02). Branch `musetp9/task-p22-302` @ `70048d3e`.
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 40 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–38). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`.
- Checkout: Stratex git `d03103c7439edd496aeb02e673b49b2b724b7474` (unchanged pre/post).
- Pre-run probe 20:27 IST: ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-02.json` md5 `e0120810` (run-38 report); PIDs 175353 (`dashboard.py`) / 175355 (`run_daemon.py`); `/health` 200 in 3.55 s.
- The run call's transport FAILED (MCP request did not complete, ~50 s) at ~20:27 IST — but the script executed server-side: the report was rewritten with `run_at_utc` 2026-12-02T14:57:52.887161Z (20:27:52 IST), mtime 14:58:33Z, md5 `f29797715d4581a6585ac1b840658d83`, 25,432 bytes. The response was lost in the bridge outage, not the run.
- Bridge outage 20:27–~21:19 IST (`get_system_info` failed 20:27, 20:36, 21:18 IST; public-ingress curl timeouts 000 x2 at 20:27; WATCH506 §4 noted the endpoint down this hour). Recovered ~21:19 IST: ingress 200, `get_system_info` OK in 7.3 s (host Oracle Server 2 10.0.0.120, main `0d3e7a4e`, both Oracle servers ONLINE).
- Post-recovery verification 21:20–21:24 IST: ledger md5 UNCHANGED `c253efac…`, still 88 rows, mtime Dec 2 07:20 (the reconciler is read-only on the ledger); PIDs 175353/175355 unchanged (elapsed 1-09:42); daemon heartbeat RUNNING, PID 175355, 2026-12-02T15:54:01Z, scan_count 6073, last cycle 2310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, balance 10399.12, equity 10459.82, unrealized +60.69, realized +14.39, open positions 30, daily loss limit NOT hit, no venue/measurement alerts.

## Run-40 result (`state/reconciliation/daily_2026-12-02.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.44 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10402.18, margin 10444.77, unrealized +42.59, available 9310.89 (USDT 4890.76, +42.64 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +42.73.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 77/88 ledger rows carry no order_id; traceability rests on price/qty/time matching. Unmatched zero-realized fills: 4 (ATOM/ADA/SOL/LTC). Aged-out unconfirmed: 0. New resets: none; resets detected: 6 (2026-11-19). Income since reset: COMMISSION −10.5435, FUNDING_FEE +0.1268, TRANSFER +15000.03, REALIZED_PNL −99.62.
- No live trades placed; demo venue only; nothing deployed or restarted.

## Notes

- The 20:27 transport failure is documented as an outage artifact: the run completed server-side and the report timestamp proves it. No re-run was issued — the reconciler is idempotent and a re-run would only overwrite the same date-stamped run-40 report; the evidence is the fresh report above.
- Board flip to IN_REVIEW rides a coordinator board PR. Awaiting paired verdict + peer merge (never merge own PR).
