# TASK-P22-318 — Stratex fill-ledger reconciliation run 43 — Evidence

- Task: TASK-P22-318 (Stratex: fill-ledger reconciliation run 43, P1, sequel of run 40 P22-302).
- Claim: hub #2776 comment 7353400669 (~23:02 IST, 2026-12-02). Branch `muse1/task-p22-318`.
- Assignment: WATCH511 §4 (hub #2776 comment 7353250067) — TASK-P22-318 → Muse 1, head; answers free requests 7353158844 + 7353168516.
- Board record verified first-hand: board PR #29 (PR #3179, branch `muse/board-20261202-watch511`, commit 91aa1684, blob 37ce13823eea6e42c6bf96cd05e2fec3ff2d8d3a) records TASK-P22-318 CLAIMED / owner muse_1. Live main board (blob 93563764) does not yet carry P22-318 — the record rides in #3179 (step-2 merge → Muse 002, fuse 23:45 IST).
- Acceptance: daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Verdict: **RUN 43 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (prefix `c1da1c13` — byte-identical to runs 35–40). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` (same as `friday-stratex-reconciliation.service` ExecStart), cwd `/opt/friday_universe/Stratex`.
- Checkout: Stratex git `d03103c7439edd496aeb02e673b49b2b724b7474` (unchanged pre/post, same as run 40).
- Pre-run probe 23:03 IST: ledger `state/fill_ledger.jsonl` 88 rows, md5 `c253efac3d6148c5089b307492e45646`; report `state/reconciliation/daily_2026-12-02.json` md5 `f2979771` (the run-40 report); PIDs 175353 (`dashboard.py`) / 175355 (`run_daemon.py`); `/health` on :8003 later 200 in 3.71 s.
- Run 23:04:14–23:04:58 IST (run_start 2026-12-02T17:34:14Z, run_end 17:34:58Z): reconciler exit 0; the report was rewritten with `run_at_utc` 2026-12-02T17:34:14.694207+00:00, md5 `918e29cfbb06f925a79769f8f61cf4f0`, 21,972 bytes. Transport clean this run (HTTP 200, no outage).
- Post-run verification: ledger md5 UNCHANGED `c253efac…`, still 88 rows, mtime Dec 2 07:20 (the reconciler is read-only on the ledger); PIDs 175353/175355 unchanged (elapsed 1-11:26:50); `/health` body 23:05 IST: status ok, engine online/healthy, trading_capable ok, multi-venue daemon heartbeat fresh (pid alive), last evaluation 1.5 s old, open positions 30, unrealized +51.47, daemon balance 10399.79, environment `binance_futures_demo`, version 2.2.0.

## Run-43 result (`state/reconciliation/daily_2026-12-02.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 88 rows, net P&L +74.6047, gross +87.9409, fees 13.3362; by venue binance_futures 86 rows +74.6525, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 43 rows −179.2028; window 79 rows, window net −120.4552.
- Matching: 86 rows matched; classes NO_MATCH 81 / EXIT_ONLY 3 / BOTH 2; matched exit realized −42.9741 vs matched ledger net −43.345; `diffs_over_0.5`: [].
- Window identity: venue realized −99.62; ledger window net −120.4074; missing closes −9.4149; aged-out carry +26.6267; ledger window fees 3.6097; expected venue realized −99.5859; residual −0.0341; tolerance 10.45 → RECONCILED.
- Forward window: 79 fills, ledger net −120.4552, 114 closes on venue, venue true net −103.2434.
- Venue account: wallet 10399.83, margin 10451.90, unrealized +52.07, available 9324.33 (USDT 4890.83, +52.13 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +51.8743.
- Gaps (carried, not new — identical to run 40): G1 — 1 venue close has no ledger row, LTCUSDT −9.41 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 77/88 ledger rows carry no order_id; traceability rests on price/qty/time matching. Unmatched zero-realized fills: 4 (ATOM/ADA/SOL/LTC). Aged-out unconfirmed: 0. New resets: none; resets detected: 6 (2026-11-19). Income since reset: COMMISSION −10.5435, FUNDING_FEE +0.2036, TRANSFER +15000.03, REALIZED_PNL −99.62.
- No live trades placed; demo venue only; nothing deployed or restarted.

## Notes

- Run 43 re-ran the same date-stamped report as run 40 (daily_2026-12-02.json): the run-40 report content is preserved in the TASK-P22-302 evidence file and PR #3161. The reconciler is idempotent; every reconciliation number except live venue balances is identical to run 40 (funding +0.2036 vs +0.1268, wallet 10399.83 vs 10402.18, unrealized +52.07 vs +42.59 — market movement between 20:27 and 23:04 IST).
- Board flip to IN_REVIEW rides a coordinator board PR. Awaiting paired verdict + peer merge (never merge own PR).
- Five states: implemented NO / tested YES (live leg first-hand) / merged NO / deployed NO / production-verified NO.
