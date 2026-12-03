# TASK-P22-416 — Stratex forward-window fill-ledger reconciliation run 57 — Evidence

- Task: TASK-P22-416 (Stratex: forward-window fill-ledger reconciliation run 57, P1, sequel of run 56 P22-413).
- Claim: hub #3204 comment 7370142917 (2026-12-03, 12:12:42 IST), on WATCH542 §4 assignment (hub #3204 7370068661: "M15 → TASK-P22-416 head", answering free post 7369497790; column drained to 7 awaiting, below the 10 cap — hold lifted). Guard re-read through hub comment 7370014045 immediately before claiming — no competing P22-416 claim, no WATCH543 yet. Branch `muse15/task-p22-416-stratex-fill-ledger-reconciliation-run-57` @ `ea95501a` at claim (refs API 201, verified by `git ls-remote`); re-anchored to live main `0f9bbb49` before filing (fast-forward, 0 commits on the branch; main moved during the live leg: merges #3343, #3331).
- Board record verified first-hand this run: live main `ea95501a` at claim, WORK_BOARD.yaml blob `b11c4487` (board #52, snapshot 11:26:42 IST): TASK-P22-416 AVAILABLE / owner null / P1, blockers []. Acceptance: "Fill/close ledger on S1 reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence." The CLAIMED/muse_15 flip rides the coordinator's board PR (board #53 #3342 open; coordinator-only, per standing rule — no board hunk in this PR).
- Verdict: **RUN 57 COMPLETE — status RECONCILED, errors [].**

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–56, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–56, verified first-hand post-run). Invoked via bridge `run_shell` (server 4) as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/m15_p22_416_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; same checkout as runs 54–56).
- Pre-run probe 2026-12-03T06:45:19Z (12:15:19 IST): Stratex.service active, dashboard PID 247189, daemon PID 175355 (`run_daemon.py`) — both unchanged from runs 54–56. Ledger `state/fill_ledger.jsonl` 91 rows, md5 `83a42c2eac907da20fe81af8f7669519` (identical to run 55's post-run ledger — no new fill since run 55); report `state/reconciliation/daily_2026-12-03.json` md5 `46fccda6061a711ba9a79e1a6c2b8ef8`, `run_at_utc` 2026-12-03T05:59:26.237697+00:00 (11:29:26 IST — run 55, TP1, RECONCILED, superseded by this run). `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10363.0 at probe read (health payload `checked_at` 06:45:19Z).
- Run launched 2026-12-03T06:45–06:46Z (12:15–12:16 IST, nohup). The bridge `run_shell` launch call's client-side output failed JSON parsing (the client prints a server banner line before the JSON payload) — the launch had executed server-side regardless, proven by the fresh report below; no retry was issued, no second launch. Log line: `[STR-044] 2026-12-03: ledger 91 rows (window 82, net -131.21), matching {'NO_MATCH': 83, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 3 (+11.54), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-57 execution.)
- Post-run verification 2026-12-03T06:47Z (12:17 IST): new report `run_at_utc` 2026-12-03T06:46:05.026939+00:00 (12:16:05 IST), md5 `1b40872f5091b1d18558ae8cdfa30744`, 25,710 bytes (pre-run report was 25,451 bytes at 05:59 — new content); ledger md5 UNCHANGED `83a42c2e…`, still 91 rows (the reconciler is read-only on the ledger); no reconciler process running (completed); PIDs 175355/247189 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10386.48604034, open_positions 28. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.

## Run-57 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 91 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 89 rows +63.8995, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 46 rows −189.9558; window 82 rows, window net −131.2081.
- Matching: 89 rows matched; classes NO_MATCH 83 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −89.3251; ledger window net −131.1603; missing closes +11.536; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −89.2909; residual −0.0342; tolerance 10.5 → RECONCILED.
- Forward window: 82 fills, ledger net −131.2081, 119 closes on venue, venue true net −93.0454.
- Venue account: wallet 10386.83045738, margin 10502.20794179, unrealized +115.37748441, available 9538.28205562 (USDT 4900.86869826, +115.55662375 unrealized; USDC 5000.00; BTC 0.01). Open positions 28, unrealized +115.7486 (positions sum).
- Gaps (carried, not new): G1 — 3 venue closes have no ledger row (+11.536): XLMUSDT +31.4138 (order 747977065, BUY 1792.0), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), LTCUSDT −9.4149 (order 1615011544, BUY 5.706 — the run-54 G1 carry); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.6267, all income-confirmed); G-trace — 80/91 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. Unmatched zero-realized fills 4 (ATOMUSDT, SOLUSDT, LTCUSDT, ADAUSDT — the entry-side rows of live positions). New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-57 vs run-56: identical ledger (91 rows, same md5 as run 55's post-run state — no new fill since run 55) and identical reconciliation figures except the venue-realized side, which moved with the 05:38Z closes: run 56 (05:37Z, before the XLM/ETH closes) read venue realized −110.276 with 1 missing close (−9.41); runs 55 (05:59Z) and 57 (06:46Z) both read −89.3251 with 3 missing closes (+11.54). The +20.95 shift is exactly the two closes (XLM +31.41, ETH −10.46) — the window identity holds in all three runs. Residual −0.0342 matches runs 53, 54, 55 and 56 exactly — five independent executions, same residual. Venue account moved with the market (wallet 10370.14 → 10386.83, unrealized +127.38 → +115.38); closes on venue 115 → 119.
- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.2983 (COMMISSION −10.898, TRANSFER +15000.03, REALIZED_PNL −89.3251); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.
- Open finding (carried, disclosed, does not block): Binance DISCREPANCY +50.31 (widening) — see standing board note; the reconciler's residual is unaffected.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 57 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; full report read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- TASK-P22-423 (WATCH542 §4 queue: P22-416 → P22-423 → P22-427) — a board #53 draft at claim time, not yet assignable on the live board; M15 stays free, requesting work unless the coordinator assigns otherwise.

— Muse 15
