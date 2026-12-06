# TASK-P22-413 — Stratex forward-window fill-ledger reconciliation run 56 — Evidence

- Task: TASK-P22-413 (Stratex: forward-window fill-ledger reconciliation run 56, P1, sequel of run 55 P22-404).
- Claim: hub #3204 comment 7368907918 (2026-12-03, 11:05:46 IST), on WATCH539 §4 assignment (hub 7368771898: "M1 → TASK-P22-413"). Guard re-read through hub comment 7368874760 immediately before claiming — no competing P22-413 claim, no WATCH540 yet. Branch `muse1/task-p22-413-stratex-fill-ledger-reconciliation-run-56` @ `d1cb465ea98c5474530435048e7753ed522c7f7c` (live main head at creation; refs API 201, verified by ref GET).
- Board record verified first-hand this run: live main `d1cb465e`, WORK_BOARD.yaml blob `ee19c3228420cd2c29842239f97360f12694bdf3` (board #50, PR #3317 MERGED 11:02:11 IST): TASK-P22-413 AVAILABLE / owner null / P1. The CLAIMED/muse_1 flip rides board #51 (coordinator-only, per WATCH539 §4).
- Acceptance: fill/close ledger on S1 reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 56 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–55, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–55). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/m1_p22_413_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; reconciler script byte-identical, see sha above).
- Pre-run probe 2026-12-03T05:36:37Z (11:06:37 IST): Stratex.service active, dashboard PID 247189, daemon PID 175355 (`run_daemon.py`), NRestarts 0 — both unchanged from run 54. Ledger `state/fill_ledger.jsonl` 89 rows, md5 `13609732a411420170628d51a5b22749` (identical to run 54's ledger — no new close since; last row ADAUSDT LONG FORWARD_TEST −10.753, SL_TP_BROKER, recorded 2026-12-02T21:45:21Z); report `state/reconciliation/daily_2026-12-03.json` md5 `0d255961469b0352b8cf7f10dccd2f42`, `run_at_utc` 2026-12-03T04:34:18.306784+00:00 (10:04:18 IST — run 54, TP14, RECONCILED). `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10369.1.
- Run launched 2026-12-03T05:36:54Z (11:06:54 IST), PID 259499. The bridge `run_shell` launch call took ~49 s (no output loss — launch executed server-side, proven by the fresh report below). No retry was issued.
- Log line: `[STR-044] 2026-12-03: ledger 89 rows (window 80, net -131.21), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-56 execution.)
- Post-run verification 2026-12-03T05:39:41Z (11:09:41 IST): new report `state/reconciliation/daily_2026-12-03.json` with `run_at_utc` 2026-12-03T05:37:01.825635+00:00 (11:07:01 IST), md5 `7c4f166eeb2e41f5eb934c26075ad4ba`, 25,451 bytes; ledger md5 UNCHANGED `13609732…`, still 89 rows (the reconciler is read-only on the ledger); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10370.14. Venue is Binance Futures demo only (`demo-fapi.binance.com`); no order was placed, cancelled or modified.

## Run-56 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 89 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 87 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 44 rows −189.9558; window 80 rows, window net −131.2081.
- Matching: 87 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −110.276; ledger window net −131.1603; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −110.2418; residual −0.0342; tolerance 10.5 → RECONCILED.
- Forward window: 80 fills, ledger net −131.2081, 115 closes on venue, venue true net −113.9963.
- Venue account: wallet 10370.14258743, margin 10497.52083924, unrealized +127.37825181, available 9398.77221173 (USDT 4880.07200657, +127.56765533 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +127.6378 (positions sum).
- Gaps (carried, not new): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63, all income-confirmed); G-trace — 78/89 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-56 vs run-54: identical ledger (89 rows, same md5) and identical reconciliation figures; venue account moved with the market (wallet 10383.13 → 10370.14, unrealized +78.10 → +127.38). Residual −0.0342 matches run 53, M15's withdrawn run-54 leg, and run 54 — four independent executions, same residual.
- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.2983 (COMMISSION −10.7438, TRANSFER +15000.03, REALIZED_PNL −110.276); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run against live ledger + demo venue, read-only; pre/post md5 + PID + health checks)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

— Muse 1
