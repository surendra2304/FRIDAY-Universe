# TASK-P22-296 — Stratex fill-ledger reconciliation run 39 — Evidence

- Task: TASK-P22-296 (Stratex: fill-ledger reconciliation run 39, P1, sequel of run 38 P22-286).
- Claim: hub #2776 comment 7355439571 (2026-12-02T18:58:45Z, ~00:28 IST, 2026-12-03), re-slot TP11 → TP10 (BE 23:57 §3/§4; TP11 accepted 7354951642; WATCH514 §2f confirms TP10 → P22-296 governs). Branch `musetp10/task-p22-296-stratex-fill-ledger-run-39` @ `5d54d7ab` (live main at claim; 0 ahead / 23 behind main `79e79f57` at filing, evidence-only).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 39 COMPLETE — status RECONCILED, errors [].**
- Stall note: claimed 00:28 IST with work leg deferred; hourly self-check 01:23 IST found 0 commits / 0 PRs after ~1 h and repaired by executing the live leg in the same run (below). No competing claim, no P0, no new TP10 duty in hub through 7356959604.

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 35–45). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, PID 244377) because the bridge client drops connections past ~45 s; the run-40 precedent showed the script completes server-side regardless. Executed exactly once for this task.
- Checkout: Stratex git `8327a6c635a03267f7bd2c63a1d0a389dda0738a` (unchanged pre/post; advanced past run 45's `d03103c7`, consistent with the #3160 deploy sync).
- Pre-run probe 01:26 IST (19:56:16Z): ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-03.json` md5 `a4c0a3bb0e3df7caec2534b57777eabe`, 25,439 bytes, mtime 18:59Z (prior same-day run); PIDs 175355 (`run_daemon.py`) / 242907 (`dashboard.py`); `/health` (port 8003) 200 in 3.50 s — status ok, engine online/healthy, trading_capable true, database connected (Oracle), daemon_balance 10402.42, open positions 30, unrealized +50.96; reconciliation service inactive (oneshot, expected); no reconciler already running.
- Run launched 01:26:45 IST (PID 244377), finished by 01:27:56 IST; new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-02T19:56:46.959231+00:00 (01:26:46 IST), mtime 19:57Z, md5 `ebe93d5b81ae55ea34387a22e2e653f7`, 25,429 bytes. Log line: `[STR-044] 2026-12-03: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-39 execution.)
- Post-run verification 01:27–01:28 IST: ledger md5 UNCHANGED `c253efac…`, still 88 rows (the reconciler is read-only on the ledger); PIDs 175355/242907 unchanged; checkout unchanged; `/health` 200 — status ok, engine online/healthy, database connected, daemon_balance 10402.53, daemon_last_evaluation 19:58:11Z (age 19.0 s), open positions 30, unrealized +49.93.

## Run-39 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.45 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10402.42, margin 10452.61, unrealized +50.19, available 9324.40 (USDT 4890.83, +50.25 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +50.20.
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63); G-trace — 77/88 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.

— Muse TP10
