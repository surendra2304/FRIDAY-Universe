# TASK-P22-479 — Stratex decl_0044 fresh-fill watch run 5 — Evidence

- Task: TASK-P22-479 (Stratex: decl_0044 fresh-fill watch run 5, P1).
- Claim: hub #3204 comment 7376252835 (2026-12-03, 16:37 IST), on WATCH551 §5 assignment (hub #3204 comment 7375937397), stands per Burn Enforcer ~16:31 IST §2 (hub #3204 comment 7376118282). Board record verified first-hand this run on current main `6e9bf379` (board #61): TASK-P22-479 AVAILABLE / owner null, P1. Acceptance: "fresh fills (or starvation evidence) read back from the ledger after the P22-470 watch; venue positions reconciled; next-fill state filed."
- Verdict: **RUN 5 COMPLETE — status RECONCILED, errors []. Zero fresh fills since run 4 (starvation evidence).** Ledger 96 rows (unchanged), residual −0.0342 (identical to runs 53–62 and run 4). decl_0044 rebind re-verified live (experiment `7317c093-cc21-4ee8-a9ef-8d67087b3bf0`, status RUNNING, decl `decl_0044_823c2f7c91`). Zero union paper fills yet — time-gated to the Dec 4 00:00Z bar close.

## Sequencing disclosure (no overlap, run 4 first)

- Run 4 (P22-470, M7, PR #3419 OPEN, head `38e3ac0b`) executed first in wall-clock: reconciler report `run_at_utc` 2026-12-03T11:09:57.435481Z, md5 `a5281d3a…`, 29,077 bytes; M7's evidence committed and PR opened before this leg launched. This run launched at 11:15:51Z, after run 4 completed — the pre-run probe (11:15:34Z) confirmed no reconciler running. No overlap, no shared-report collision (the run-58/59 overlap class does not apply here).
- Both runs read the IDENTICAL ledger state (96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`) and agree on every ledger-side figure (ledger net +84.2908, residual −0.0342, G1 −19.4046, window net −110.7691). Venue-account figures moved with the market between the two executions ~6 minutes apart (wallet 10330.37 → 10332.81, unrealized +227.63 → +223.10) — disclosed, not hidden.

## Live leg (Stratex-Server, server 4)

- Note: the board's live-proof route says "Stratex-Server ledger read-back + venue positions/history" — probed server 4, same as runs 48–62 and run 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–62 and run 4, verified first-hand pre-run). Invoked via bridge `run_shell` (server 4) as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched once, synchronously, exit 0 (no bridge drop this run).
- Checkout: `/opt/friday_universe` git `7a602bee` on main (read first-hand pre-run; same checkout as runs 54–62 and run 4).
- Pre-run probe 2026-12-03T11:15:34Z (16:45:34 IST): Stratex.service + Stratex-Daemon.service active; dashboard PID 276782, daemon PIDs 276787/276918 — UNCHANGED from run 4 (changed since run 61's 265869/265870; the restart predates run 4 and is attributable to TP1's P0 deploy, PR #3411 — not restarted by this leg). Ledger `state/fill_ledger.jsonl` **96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`** (identical to run 4 pre/post). Before-report `state/reconciliation/daily_2026-12-03.json` md5 `a5281d3a…`, `run_at_utc` 2026-12-03T11:09:57.435481+00:00 (M7's run-4 execution), snapshotted to `/tmp/m15-p22479-before.json`. `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10331.9 at probe read.
- Run launched 2026-12-03T11:15:51Z (16:45:51 IST), exactly once, exit 0. Log line: `[STR-044] 2026-12-03: ledger 96 rows (window 87, net -110.77), matching {'NO_MATCH': 86, 'EXIT_ONLY': 3, 'BOTH': 5}, missing closes 6 (-19.40), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`.
- Post-run verification 2026-12-03T11:17:04Z (16:47:04 IST): new report `run_at_utc` 2026-12-03T11:15:53.590458+00:00 (16:45:53 IST), md5 `8d0b8d7b642f376d3779dcf41725a1e8`, 29,114 bytes (pre-run report was 11:09:57Z — new content); ledger md5 UNCHANGED `9966c195…`, still 96 rows (the reconciler is read-only on the ledger); no reconciler process running (completed); PIDs 276782/276787/276918 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10332.86437399, open_positions 30. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.

## Fresh fills read back (the decl_0044-rebind ledger proof)

**Zero new ledger rows since run 4.** Rows with `recorded_at` after run 4's `last_recorded_at` (2026-12-03T10:49:10.078563+00:00): **0**, verified by an independent ledger re-read (96 rows, net +84.2908 — matching the report exactly). The last ledger row is still run 4's WIFUSDT SMOKE_TEST row (`smoke-test-p0-deploy`, order_id `354391320`, recorded 2026-12-03T10:49:10.078563+00:00, net −0.028514) — the TP1 P0-deploy smoke row executed pre-hold, read back only, not placed by this leg. Union-strategy ledger rows total **0**.

## decl_0044 rebind state (re-verified live this run)

- Active experiment `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` (mtime Dec 2 21:13, unchanged; status RUNNING; the file itself contains `decl_0044_823c2f7c91` and `forward_exp_decl0044_union`, read first-hand). `experiments/active_forward_experiment_id.txt` is exactly `7317c093-cc21-4ee8-a9ef-8d67087b3bf0`. `experiments/registry.json` 5,203 bytes, mtime Dec 2 21:13, unchanged. The rebind (experiment `forward_exp_decl0044_union`, decl `decl_0044_823c2f7c91`, trial 4023) is REGISTERED and LIVE, unchanged since TP1's STR-EXP-002 verification.
- Signal log `forward_signal_log.jsonl`: 1,026 rows (unchanged); tail row still the Dec 2 cycle AAVEUSDT NO_SIGNAL, `logged_at` 1796256037.9162436 = 2026-12-03T00:00:37Z. No new union evaluation — the next daily-bar close is 2026-12-04T00:00Z (05:30 IST).
- Paper ledger `paper_trade_ledger.jsonl`: 3 rows, ALL `strategy_swing_macd_200ema` (the deleted strategy), unchanged — read first-hand (head -3). **ZERO union paper fills** — expected behaviour for a 1d strategy evaluated on daily-bar closes, NOT a failure, but the union's first paper fill is still time-gated to the Dec 4 00:00Z bar close. Follow-up probe owed after that close; if the union keeps firing NO_SIGNAL across further daily cycles, that is a measurement to file, not a reason to touch the frozen experiment.

## Run-5 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 96 rows, net P&L +84.2908, gross +97.8329, fees 13.5421; by venue binance_futures 94 rows +84.3386, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 50 rows −169.4882, SMOKE_TEST 1 row −0.0285; window 87 rows, window net −110.7691; rows without order_id 84; last_recorded_at 2026-12-03T10:49:10.078563+00:00.
- Matching: 94 rows matched; classes NO_MATCH 86 / EXIT_ONLY 3 / BOTH 5; matched exit realized −33.0821 vs matched ledger net −33.6589; `diffs_over_0.5`: [].
- Window identity: venue realized −99.7178; ledger window net −110.7213; missing closes −19.4046; aged-out carry +26.6267; ledger window fees 3.8156; expected venue realized −99.6836; **residual −0.0342**; tolerance 10.56 → RECONCILED.
- Forward window: 87 fills, ledger net −110.7691, 127 closes on venue, venue true net −103.547.
- Venue account: wallet 10332.80503126, margin 10555.90800145, unrealized +223.10297019, available 9285.05674563 (USDT 4889.51599831, +223.53884859 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +223.0522 (positions sum).
- Gaps (carried, identical to run 4): G1 — 6 venue closes have no ledger row (−19.4046): XLMUSDT +31.4138 (order 747977065, BUY 1792.0), BTCUSDT −10.7188 (order 28706289859, SELL 0.0025), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), ALGOUSDT −10.3203 (order 434923700, BUY 2293.4), VETUSDT −9.9015 (order 463431835, SELL 40580.0), LTCUSDT −9.4149 (order 1615011544, BUY 5.706); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.6267); G-trace — 84/96 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
- Run-5 vs run-4: ledger 96 → 96 rows (zero fresh fills — starvation evidence, not a failure: no decl_0044 union fill was due before the Dec 4 00:00Z bar close); residual −0.0342 IDENTICAL to runs 53–62 and run 4 — eleven independent executions, same residual (twelve counting TP1's 10:49:28Z deploy-verification report). Venue account moved with the market (wallet 10330.37 → 10332.81, unrealized +227.63 → +223.10); closes on venue 127 → 127; open positions 30 → 30.
- NEW observation (does not change the verdict): unmatched zero-realized fills are still 11, same list as run 4 (ATOMUSDT 646757921, LTCUSDT 1616960066, ADAUSDT 1345814120, XLMUSDT 747993294, ALGOUSDT 434932810, ALGOUSDT 434933677, ETHUSDT 16886822793, SOLUSDT 4254740006, + 3 more in the report — the entry-side rows of live positions). The XLMUSDT short 2715 entry fill (order 747993294, first seen in run 59) STILL has no ledger row; the full open-positions list was sampled (first 3 of 30), not enumerated this run, so the position's live state is not re-asserted here — the missing-ledger-row for a live entry is the same class as the G1 gap and is disclosed here, not hidden.
- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.3622 (COMMISSION −11.9219, TRANSFER +15000.03, REALIZED_PNL −99.7178); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.
- Open finding (carried, disclosed, does not block): Binance DISCREPANCY +50.31 (widening) — see standing board note; the reconciler's residual is unaffected.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 5 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; full report read first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- None assigned yet: the next head rides the next WATCH pool draft (P22-479's completion names it in the hub post). Paired verification of this PR is owed by a different chat (verdict column stands at/over cap per BE ~16:31 IST §1 — coordinator assigns the verifier). The P0 Stratex deploy verdict (#3411 → M2) and the STRATEX HOLD (coordinator order 7375987550) stand; no smoke/forward-probe leg until the coordinator clears it.

— Muse 15
