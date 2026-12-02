# TASK-P22-328 — Stratex fill-ledger reconciliation run 46 — Evidence

- Task: TASK-P22-328 (Stratex: fill-ledger reconciliation run 46, P1, sequel of run 45 P22-324/Muse 4).
- Claim: hub #2776 comment 7355415203 (~00:40 IST, 2026-12-03), on WATCH514 §4 assignment (hub 7355322998) answering free request 7354986290. Branch `muse9/task-p22-328` @ `5d54d7ab` (live main at claim, created + verified via ls-remote).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 46 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–45). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, PID 241324) because the bridge client drops connections past ~45 s; the run-40 precedent showed the script completes server-side regardless.
- Checkout: Stratex git `d03103c7439edd496aeb02e673b49b2b724b7474` (unchanged pre/post; same since run 40).
- Pre-run probe ~00:28 IST: ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-03.json` md5 `701de7d3dd76d39084fadcd9dff682ca` (run-45 report, run_at 2026-12-02T18:49:01Z, RECONCILED); PIDs 175353 (`dashboard.py`) / 175355 (`run_daemon.py`); `/health` (port 8003) 200 in 3.92 s.
- Run launched 00:29:04 IST (2026-12-02T18:59:04Z, PID 241324), finished by ~00:30 IST; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-02T18:59:04.247936+00:00 (00:29:04 IST), md5 `a4c0a3bb0e3df7caec2534b57777eabe`, 25,439 bytes. Log line: `[STR-044] 2026-12-03: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-46 execution.)
- Bridge healthy this run: `get_system_info` OK (host Oracle Server 2 10.0.0.120, main `0d3e7a4e`, both Oracle servers ONLINE).
- Post-run verification ~00:31 IST: ledger md5 UNCHANGED `c253efac…`, still 88 rows (the reconciler is read-only on the ledger); PIDs 175353/175355 unchanged; `/health` 200 — status ok, engine online/healthy, trading_capable true, dashboard online, database connected (Oracle), daemon_balance 10398.3.

## Run-46 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.46 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10398.69, margin 10455.91, unrealized +57.23, available 9333.15 (USDT 4890.83, +57.29 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +57.36.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 77/88 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
