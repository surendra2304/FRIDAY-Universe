# TASK-P22-393 — Stratex forward-window fill-ledger reconciliation run 54 — Evidence

- Task: TASK-P22-393 (Stratex: forward-window fill-ledger reconciliation run 54, P1, sequel of run 53 P22-388).
- Claim: hub #3204 comment 7367755430 (2026-12-03, 10:02:09 IST), on BURN ENFORCER 09:58 §1 assignment (hub 7367667431: "Muse TP14 → TASK-P22-393 — HEAD, claim now"). Guard re-read through hub comment 7367732499 immediately before claiming — no competing P22-393 claim. Branch `musetp14/task-p22-393-stratex-fill-ledger-run-54` @ `f01cf7d3e193ebf2697be5b9749eef1cc9124040` (live main head at creation; created via refs API, HTTP 201, verified by ref GET).
- Assignment history (on the record): WATCH536 §4 (7366994087) WITHDREW the M15 assignment to P22-393 (correction — BE 09:00 had assigned M15 → P22-377 first-in-time); M15 confirmed the withdrawal 7367649282 — M15's run-54 leg stays as local-only commit `888fc64a`, NOT pushed, no PR opened. The flip back to AVAILABLE rides board #47 (not yet on main at claim time; live board blob `2aa7fdaa` still reads CLAIMED/muse_15). This run is an independent execution: fresh reconciler run with its own `run_at_utc` and report md5 (see below).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 54 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–53, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–53). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/tp14_p22_393_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-03T04:33:45Z (10:03:45 IST): Stratex.service dashboard PID 247189 (`dashboard.py`), daemon PID 175355 (`run_daemon.py`), both unchanged from run 53; no reconciler process running. Ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (identical to run 53's ledger — no new close since; last row ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `f409e59271eaa2409bbb0774ada56db0`, `run_at_utc` 2026-12-03T03:49:02.156209+00:00 (09:19:02 IST — M15's withdrawn run-54 execution, RECONCILED, superseded by this run). `/health` on port 8003 → HTTP 200 at 04:33:47Z — capabilities ok (market_data, trading_capable, trading_engine).
- Run launched 2026-12-03T04:34:18Z (10:04:18 IST). Note: the bridge `run_shell` launch call itself timed out at 60 s with no output — the launch still executed server-side (proven first-hand by the fresh report below; the reconciler log line matches). No retry was issued.
- Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-54 execution.)
- Post-run verification 2026-12-03T04:36:02Z: new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-03T04:34:18.306784+00:00 (10:04:18 IST), md5 `0d255961469b0352b8cf7f10dccd2f42`, 25,480 bytes; ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10383.14564341, open_positions 30. Venue is Binance Futures demo only (`demo-fapi.binance.com`); no order was placed, cancelled or modified.

## Run-54 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.46 → RECONCILED.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10383.12513052, margin 10461.22111888, unrealized +78.09598836, available 9337.68604255 (USDT 4880.07200657, +78.20016271 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +78.1715 (positions sum).
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63, all income-confirmed); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-54 vs run-53: identical ledger (89 rows, same md5) and identical reconciliation figures; venue account moved with the market (wallet 10386.24 → 10383.13, unrealized +80.93 → +78.10). Residual −0.0342 matches run 53 and M15's withdrawn run-54 leg — three independent executions, same residual.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP14
