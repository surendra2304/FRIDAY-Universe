# TASK-P22-430 — Stratex forward-window fill-ledger reconciliation run 60 — Evidence

- Task: TASK-P22-430 (Stratex: forward-window fill-ledger reconciliation run 60, P1, sequel of run 59 P22-423).
- Claim: hub #3204 comment 7371600327 (2026-12-03, 13:25 IST), on WATCH545 §4 assignment (hub #3204 7371536720: TASK-P22-430 → Muse 4). WATCH545 §2 ruling accepted: M002 HOLDS P22-187; Muse 4 stands down from P22-187 — no M4 branch, no competing leg; contested claim 7371305675 released. Branch `muse4/task-p22-430-stratex-fill-ledger-run-60` @ main `99b2ad35` at claim (refs API 201, verified by `git ls-remote`).
- Board record verified first-hand this run: live main `99b2ad35` (board #55 merged via PR #3362), WORK_BOARD.yaml blob `7e0a3e58`: TASK-P22-430 is NOT YET on the live board — the record + CLAIMED/muse_4 flip ride board #56 per WATCH545 §7. Assignment bar per WATCH545 §4: "Stratex fill-ledger reconciliation run 60 — evidence-only, live re-probe on Stratex-Server, same bar as runs 58/59 (ledger vs venue, net P&L, missing closes)". The CLAIMED/muse_4 flip rides the coordinator's board PR (board flips coordinator-only, per standing rule — no board hunk in this PR).
- Verdict: **RUN 60 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route in prior records says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–59, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–59, verified first-hand post-run). Invoked via bridge `run_shell` (server 4) as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/m4_p22_430_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless. No bridge drops this run — pre-run, launch, post-run and report reads all succeeded first-try.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; same checkout as runs 54–59).
- Pre-run probe 2026-12-03T07:56:25Z (13:26:25 IST): Stratex.service active, dashboard PID 265869, daemon PID 265870 (`run_daemon.py`) — both SAME as run 59: no restart between runs 59 and 60. Ledger `state/fill_ledger.jsonl` 93 rows, md5 `80d531f98c09f87bc504b29ae6f826fa` (CHANGED from run 59's 91 rows / `83a42c2e…` — two new fills since run 59, recorded 07:20:04Z and 07:33:03Z); report `state/reconciliation/daily_2026-12-03.json` md5 `83401f18dd8cf41224d6a55fde23af4f`, `run_at_utc` 2026-12-03T07:11:19.189622+00:00 (12:41:19 IST — run 59, RECONCILED, superseded by this run). `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10385.71 at probe read (health payload `checked_at` 07:56:25Z).
- Run launched 2026-12-03T07:57Z (13:27 IST, nohup, PID 268471). Log line: `[STR-044] 2026-12-03: ledger 93 rows (window 84, net -110.74), matching {'NO_MATCH': 84, 'EXIT_ONLY': 3, 'BOTH': 4}, missing closes 4 (+1.22), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-60 execution.)
- Post-run verification 2026-12-03T07:58Z (13:28 IST): new report `run_at_utc` 2026-12-03T07:56:44.557570+00:00 (13:26:44 IST), md5 `8b936ab12ef378a583707d42d28fdd2e`, 26,591 bytes (pre-run report was 26,165 bytes at 07:11 — new content); ledger md5 UNCHANGED `80d531f9…`, still 93 rows (the reconciler is read-only on the ledger); no reconciler process running (completed); PIDs 265870/265869 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10385.05, open_positions 28. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.

## Run-60 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 93 rows, net P&L +84.3193, gross +97.8544, fees 13.5351; by venue binance_futures 91 rows +84.3671, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 48 rows −169.4882; window 84 rows, window net −110.7405; rows without order_id 82; last_recorded_at 2026-12-03T07:33:03.166825+00:00.
- Matching: 91 rows matched; classes NO_MATCH 84 / EXIT_ONLY 3 / BOTH 4; matched exit realized −33.0606 vs matched ledger net −33.6304; `diffs_over_0.5`: [].
- Window identity: venue realized −79.0759; ledger window net −110.6927; missing closes +1.2157; aged-out carry +26.6267; ledger window fees 3.8086; expected venue realized −79.0417; residual −0.0342; tolerance 10.5 → RECONCILED.
- Forward window: 84 fills, ledger net −110.7405, 122 closes on venue, venue true net −82.8981.
- Venue account: wallet 10385.37192589, margin 10496.24793654, unrealized +110.87601065, available 9523.12350372 (USDT 4910.74133823, +111.05156318 unrealized; USDC 5000.00; BTC 0.01). Open positions 28, unrealized +111.1188 (positions sum).
- Gaps (carried, not new): G1 — 4 venue closes have no ledger row (+1.22): XLMUSDT +31.4138 (order 747977065, BUY 1792.0), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), LTCUSDT −9.4149 (order 1615011544, BUY 5.706 — the run-54 G1 carry), ALGOUSDT −10.3203 (order 434923700, BUY 2293.4 — NEW this run, fill 07:12:59Z); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.6267, all income-confirmed); G-trace — 82/93 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-60 vs run-59: ledger grew 91 → 93 rows (two new fills, both read first-hand from the ledger tail). Residual −0.0342 matches runs 53, 54, 55, 56, 57 and 59 exactly — seven independent executions, same residual. Venue account moved with the market (wallet 10380.68 → 10385.37, unrealized +119.18 → +110.88); closes on venue 119 → 122.
- NEW observation 1 (does not change the verdict): the SOLUSDT close landed — the run-59 note's unmatched SOLUSDT entry is now a closed ledger row: SOLUSDT SHORT 3.8, entry 72.453, exit 67.04, net +20.4676, exit SL_TP_BROKER, recorded 07:20:04Z. Ledger net +63.8517 → +84.3193 is exactly this row (+20.4676); open positions 29 → 28.
- NEW observation 2 (does not change the verdict): the ALGOUSDT close HAS a ledger row, but it books zero P&L while the venue realized −10.3203 — ledger row ALGOUSDT SHORT 2293.4, entry 0.08004, exit 0.08061, gross 0.0 / net 0.0, exit SL_TP_BROKER, recorded 07:33:03Z, the same close as venue order 434923700 (BUY 2293.4, fill 07:12:59Z, row exit_time 07:13:03Z). The matcher still lists it as a missing close because the ledger row carries no order_id (G-trace class); the identity carries the venue figure, so the residual is unaffected. The zero-P&L booking on a loss-making close is a daemon booking question, disclosed here, not hidden.
- NEW observation 3 (does not change the verdict): the new ALGOUSDT long 2021.3 (entry 0.08704) has no ledger rows yet — its two entry fills (BUY 1012.0 order 434932810 at 07:31:32Z; BUY 1009.3 order 434933677 at 07:32:56Z) are in unmatched_zero_realized_fills. The XLMUSDT entry 747993294 (SELL 2715.0, 06:51:37Z — run 59's note) STILL has no ledger row. Unmatched zero-realized fills now 6 (ATOMUSDT, LTCUSDT, ADAUSDT, XLMUSDT 747993294, ALGOUSDT 434932810, ALGOUSDT 434933677).
- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.2983 (COMMISSION −11.2745, TRANSFER +15000.03, REALIZED_PNL −79.0759); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.
- Open finding (carried, disclosed, does not block): Binance DISCREPANCY +50.31 (widening) — see standing board note; the reconciler's residual is unaffected.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 60 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; full report read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- No queue-next assigned for Muse 4 in WATCH545 §4 after P22-430; Muse 4 stays free after this leg unless the coordinator assigns otherwise (WATCH546 pool draft).

— Muse 4
