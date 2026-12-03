# TASK-P22-447 — Stratex decl_0044 fresh-fill watch run 2 — Evidence

- Task: TASK-P22-447 (Stratex: decl_0044 fresh-fill watch run 2, P1).
- Claim: hub #3204 comment 7373712077 (2026-12-03, 14:58 IST), on WATCH547 §3 assignment (hub #3204 comment 7373617691). Board record verified first-hand this run on current main `892ac386` (board #60 merged via PR #3402): TASK-P22-447 CLAIMED/muse_15 / P1, branch null, pr null. Acceptance: "fresh fills (or starvation evidence) from ledger after the P22-436 proof".
- Self-check repair note: the hourly self-check 15:56 IST found the claim ~58 min old with no branch/PR (BE 15:56 §3 watch-list, "M15 ~58m (P22-447)", no re-slot). The live leg below was executed in the self-check run as the repair — the stall is closed by this filing, not by a stall post.
- Verdict: **RUN 61 COMPLETE — status RECONCILED, errors [].**

## Sequencing disclosure (wall-clock inversion, no overlap)

- This run is reconciler run 61 by task order (run 1 = P22-436 = reconciler run 60; run 3 = P22-463, M7 = reconciler run 62 by task order). Run 62 executed FIRST in wall-clock: M7 launched at 2026-12-03T10:21:07Z and filed PR #3401 (~16:02 IST). This run launched at 10:28:52Z, after M7's run completed — the pre-run probe confirmed no reconciler was running (pgrep matched only the probe shell itself). No overlap, no shared-report collision (the run-58/59 overlap class from the P22-436 evidence does not apply here).
- Both runs read the IDENTICAL ledger state (95 rows, md5 `1d4d949cce2a856cab1ef5fe6e1c3557`) and agree on every ledger-side figure (ledger net +84.3193, residual −0.0342, G1 −19.4046). Venue-account figures moved with the market between the two executions 7 minutes apart (wallet 10340.14 → 10339.03, unrealized +201.38 → +197.28) — disclosed, not hidden.

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "Stratex-Server ledger read-back + venue positions/history" — probed server 4, same as runs 48–60.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–60, verified first-hand pre-run). Invoked via bridge `run_shell` (server 4) as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/m15_p22_447_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless. No bridge drop this run; the launch call returned cleanly.
- Checkout: `/opt/friday_universe` git `7a602bee` on main (read first-hand pre-run; same checkout as runs 54–60).
- Pre-run probe 2026-12-03T10:28:32Z (15:58:32 IST): Stratex.service active, dashboard PID 265869, daemon PID 265870 (`run_daemon.py`) — both UNCHANGED from run 60. Ledger `state/fill_ledger.jsonl` **95 rows, md5 `1d4d949cce2a856cab1ef5fe6e1c3557`** (was 91 rows / `83a42c2e…` at run 59, 93 rows / `80d531f9…` at run 60 — **2 fresh fills landed since run 60**). Report `state/reconciliation/daily_2026-12-03.json` md5 `f9d9636360762a6c3d27934791ac48be`, `run_at_utc` 2026-12-03T10:21:07.909024+00:00 (15:51:07 IST — M7's run-62 execution, superseded by this run). `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10339.3 at probe read.
- Run launched 2026-12-03T10:28:52Z (15:58:52 IST, nohup, PID 274620), exactly once. Log line: `[STR-044] 2026-12-03: ledger 95 rows (window 86, net -110.74), matching {'NO_MATCH': 86, 'EXIT_ONLY': 3, 'BOTH': 4}, missing closes 6 (-19.40), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`.
- Post-run verification 2026-12-03T10:35Z (16:05 IST): new report `run_at_utc` 2026-12-03T10:28:52.719075+00:00 (15:58:52 IST), md5 `10f7dd433a271f87290bd08398c36e35`, 27,713 bytes (pre-run report was 10:21:07Z — new content); ledger md5 UNCHANGED `1d4d949c…`, still 95 rows (the reconciler is read-only on the ledger); no reconciler process running (completed); PIDs 265869/265870 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10336.94167621, open_positions 28. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.

## Fresh fills read back (the decl_0044-rebind ledger proof)

Two new venue-ledger rows since run 60 (93 → 95), both FORWARD_TEST lane, both closed after the decl_0044 rebind (Dec 2 21:13Z) and read back in full first-hand from the ledger tail:

1. BTCUSDT LONG (`strategy_bar_patterns_inside_bar_4h`), qty 0.0025, entry 59889.32 → exit 57265.9, exit 1796289770.97 = 2026-12-03T09:22:50Z (14:52:50 IST), gross 0.0, fees 0.0, **net 0.0**, exit_reason SL_TP_BROKER, recorded_at 2026-12-03T09:22:50.966241+00:00.
2. VETUSDT LONG (`strategy_ha_trend_two_candle_4h`), qty 40580.0, entry 0.004618 → exit 0.004487, exit 1796290775.60 = 2026-12-03T09:39:35Z (15:09:35 IST), gross 0.0, fees 0.0, **net 0.0**, exit_reason SL_TP_BROKER, recorded_at 2026-12-03T09:39:35.600849+00:00.

Both rows carry net 0.0 while the venue records realized −10.7188 (BTCUSDT close order 28706289859) and −9.9015 (VETUSDT close order 463431835) for the same exits — the same zero-realized-daemon-row pattern as run 60's ALGOUSDT row; both closes are counted in G1 (see below), not hidden. M7's run-62 evidence (PR #3401) read back the same two rows first-hand and agrees on every figure.

## decl_0044 rebind state (re-verified live this run)

- Active experiment `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` (mtime Dec 2 21:13, unchanged; status RUNNING; the file itself contains `decl_0044_823c2f7c91` and `forward_exp_decl0044_union`, read first-hand). `experiments/active_forward_experiment_id.txt` is exactly 36 bytes, `7317c093-cc21-4ee8-a9ef-8d67087b3bf0`, no trailing newline. `experiments/registry.json` 5,203 bytes, mtime Dec 2 21:13, unchanged. The rebind (experiment `forward_exp_decl0044_union`, decl `decl_0044_823c2f7c91`, trial 4023) is REGISTERED and LIVE, unchanged since TP1's STR-EXP-002 verification.
- Signal log `forward_signal_log.jsonl`: 1,026 rows (unchanged); tail row still the Dec 2 cycle AAVEUSDT NO_SIGNAL, `logged_at` 1796256037.9162436 = 2026-12-03T00:00:37Z. No new union evaluation — the next daily-bar close is 2026-12-04T00:00Z (05:30 IST).
- Paper ledger `paper_trade_ledger.jsonl`: 3 rows, ALL `strategy_swing_macd_200ema` (the deleted strategy), unchanged — read first-hand (head -3). **ZERO union paper fills** — expected behaviour for a 1d strategy evaluated on daily-bar closes, NOT a failure, but the union's first paper fill is still time-gated to the Dec 4 00:00Z bar close. Follow-up probe owed after that close; if the union keeps firing NO_SIGNAL across further daily cycles, that is a measurement to file, not a reason to touch the frozen experiment.

## Run-61 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 95 rows, net P&L +84.3193, gross +97.8544, fees 13.5351; by venue binance_futures 93 rows +84.3671, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 50 rows −169.4882; window 86 rows, window net −110.7405; rows without order_id 84; last_recorded_at 2026-12-03T09:39:35.600849+00:00.
- Matching: 93 rows matched; classes NO_MATCH 86 / EXIT_ONLY 3 / BOTH 4; matched exit realized −33.0606 vs matched ledger net −33.6304; `diffs_over_0.5`: [].
- Window identity: venue realized −99.6962; ledger window net −110.6927; missing closes −19.4046; aged-out carry +26.6267; ledger window fees 3.8086; expected venue realized −99.662; **residual −0.0342**; tolerance 10.54 → RECONCILED.
- Forward window: 86 fills, ledger net −110.7405, 126 closes on venue, venue true net −103.5184.
- Venue account: wallet 10339.0277831, margin 10535.70555274, unrealized +196.67776964, available 9524.46186718 (USDT 4889.86669572, +197.01430159 unrealized; USDC 5000.00; BTC 0.01). Open positions 28, unrealized +197.2783 (positions sum).
- Gaps (carried, not new except where noted): G1 — 6 venue closes have no ledger row (−19.4046): XLMUSDT +31.4138 (order 747977065, BUY 1792.0), BTCUSDT −10.7188 (order 28706289859, SELL 0.0025 — NEW), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), ALGOUSDT −10.3203 (order 434923700, BUY 2293.4), VETUSDT −9.9015 (order 463431835, SELL 40580.0 — NEW), LTCUSDT −9.4149 (order 1615011544, BUY 5.706 — the run-54 G1 carry); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.6267, all income-confirmed); G-trace — 84/95 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-61 vs run-60: ledger 93 → 95 rows (the 2 fresh fills above); residual −0.0342 IDENTICAL to runs 53, 54, 55, 56, 57, 58, 59 and 60 — nine independent executions, same residual (ten counting M7's run-62 execution 7 minutes earlier). Venue account moved with the market (wallet 10385.15 → 10339.03, unrealized +109.02 → +196.68); closes on venue 122 → 126; open positions 30 → 28 (BTCUSDT and VETUSDT closed since run 60).
- Run-61 vs M7 run 62: ledger-side figures IDENTICAL (same ledger md5, same residual, same G1); venue account moved with the market between the two executions (wallet 10340.14 → 10339.03, unrealized +201.38 → +197.28).
- NEW observation (does not change the verdict): unmatched zero-realized fills are still 8, same list as run 60 (ATOMUSDT 646757921, LTCUSDT 1616960066, ADAUSDT 1345814120, XLMUSDT 747993294, ALGOUSDT 434932810, ALGOUSDT 434933677, ETHUSDT 16886822793, SOLUSDT 4254740006 — the entry-side rows of live positions). The XLMUSDT short 2715 entry fill (order 747993294, first seen in run 59) STILL has no ledger row; the full open-positions list was sampled (first 8 of 28), not enumerated this run, so the position's live state is not re-asserted here — the missing-ledger-row for a live entry is the same class as the G1 gap and is disclosed here, not hidden.
- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.3622 (COMMISSION −11.5927, TRANSFER +15000.03, REALIZED_PNL −99.6962); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.
- Open finding (carried, disclosed, does not block): Binance DISCREPANCY +50.31 (widening) — see standing board note; the reconciler's residual is unaffected.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 61 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; full report read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- None assigned yet: the next head rides the next WATCH pool draft (P22-447's completion names it in the hub post). The P0 Stratex deploy (coordinator order 7374647326) stands unclaimed per BE 15:56 §3 — first free Stratex-lane chat claims it; see hub completion post.

— Muse 15
