# TASK-P22-286 — Stratex fill-ledger reconciliation run 38 (evidence)

- **Task:** Stratex: fill-ledger reconciliation run 38 — daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 2. **Claim:** hub #2776 comment 7346528407, 2026-12-02 ~18:42 IST (pool pull; board record on board PR #3134 blob `367980f5`: TASK-P22-286 AVAILABLE / owner null / P1, WATCH503 §8). Branch `muse2/task-p22-286-stratex-fill-ledger-reconciliation-run-38` @ main `224f9e5b` (refs API, read-back verified). No board hunk — board flips are coordinator-only (ruling 7200564540 §3).
- **Lineage (stated plainly):** board sequel of run 37 (TASK-P22-258, PR #3117). PR #3117 was merged over a NOT VERIFIED verdict (HOLD violation, coordinator ruling hub 7346439765: "re-verify the task properly under a fresh paired verdict"). This run is that fresh reconciliation, filed for a fresh paired verdict; nothing here relies on the #3117 merge counting. Run-number drift disclosed: run 36's lineage note records an earlier P22-208 "run 38" label (PR #3036) — the board title governs this filing; no unilateral renumbering.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, report `venue: binance_futures_demo`). Read-only throughout — signed GETs only (the reconciler's reader is GET-only and fail-closed on non-demo env); no order placed, cancelled or modified; the ledger was never written; no env flip; no live-money action. No service started, restarted or stopped.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 35/36/37 and to main) run live on Stratex-Server (bridge server 4, hostname `stratex-server`) from the live checkout at `d03103c7439edd496aeb02e673b49b2b724b7474`. Run at 2026-12-02T13:13:32Z / 18:43 IST, report at `Stratex/state/reconciliation/daily_2026-12-02.json` (md5 `e01208109f692d4ad4bc9ba4297ea26d`, 25,454 bytes), snapshotted server-side. Pre-run report (2026-12-02T07:09:41Z, the run-37 leg, md5 `bf1e82b4b849a32e8ac146aca3770ce5`, RECONCILED) snapshotted before the run. State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`. Exact command in §6.
- **Host note:** live state on Stratex-Server; dashboard/API pid 175353 (`dashboard.py`, :8003) and daemon pid 175355 (`Stratex/autonomy/run_daemon.py`) — the same PIDs runs 35/36/37 recorded, both alive before and after this run; daemon untouched, nothing restarted. Gateway `127.0.0.1:8003/health` returned HTTP 200 in 3.99 s.

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.46 USDT — identical to runs 35/36/37 and to the standing residual carried since run 9 (root cause: the INJUSDT micro-close's recorded realised −0.17 vs income-confirmed −0.136, a 0.034 gap; the INJUSDT carry entry still shows exactly that pair). One new close landed since run 36 — LTCUSDT LONG −10.6221 (FORWARD_TEST, `SL_TP_BROKER`, exit 2026-12-02T07:20:38Z) — and it reconciles cleanly: ledger 88 rows (md5 `c253efac3d6148c5089b307492e45646`), venue realised moved −89.0952 → −99.62, residual unchanged to the fourth decimal. Missing closes: **1** (LTCUSDT, −9.4149). Aged-out carry: **34 orders, +26.6267**, all income-confirmed, 0 unconfirmed. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). Errors `[]`.

## §1 — Window numbers (run 38 vs runs 36/37)

| Figure | This run (P22-286, 13:13 UTC) | Run 36 (P22-165, 06:15 UTC) | Run 37 (P22-201, 04:14 UTC) |
|---|---|---|---|
| Ledger closes, all time | 88 rows (md5 `c253efac…`) | 87 rows (md5 `7e608dc2…`) | 87 rows |
| Ledger net P&L (all time) | **+74.6047** (gross +87.9409, fees 13.3362) | +85.2268 (gross +98.4657, fees 13.2389) | +85.2268 |
| Ledger closes in forward window | 79 rows | 78 rows | 78 rows |
| Ledger window net P&L | **−120.4552** (Binance −120.4073 + OANDA −0.0478) | −109.8331 | −109.8331 |
| Ledger window fees | 3.6097 | 3.5124 | 3.5124 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 43 rows −179.2028 | (none) 45 +253.8075; FORWARD_TEST 42 −168.5807 | same as run 36 |
| Venue closes in window (report) | 114 (79 ledger + 1 missing + 34 carry) | 113 | 113 |
| Venue window true net P&L (report, incl. carry) | **−103.2434** | −92.6213 | −92.6213 |
| Venue account at run time | wallet 10,402.1644, margin 10,458.6147, unrealised +56.4503, available 9,330.5458 USDT (USDT 4,890.7567 + USDC 5,000 + BTC 0.01) | wallet 10,411.3045, margin 10,456.6585, unrealised +45.3541, available 9,339.7456 | wallet 10,413.4353, margin 10,455.3664, unrealised +41.9311, available 9,336.9006 |
| Open positions at run time | 30, unrealised +57.0211 (positions sum) | 30, unrealised +45.3929 | 30, unrealised +42.0546 |
| Venue income since reset | REALIZED_PNL **−99.62**, COMMISSION **−10.5435**, FUNDING_FEE **+0.1268**, TRANSFER +15,000.03 | REALIZED −89.0952, COMMISSION −10.3349, FUNDING −0.0035, TRANSFER +15,000.03 | same as run 36 |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` | `[]` |

Change run 36 → this run: **exactly one new ledger close** (LTCUSDT LONG −10.6221 net, FORWARD_TEST, `SL_TP_BROKER`, exit 2026-12-02T07:20:38Z / 12:50 IST) and its venue footprint: REALIZED_PNL −89.0952 → −99.62 (−10.5248 realised; net −10.6221 = realised −10.5248 − fees 0.0973, fees delta 13.3362 − 13.2389 = 0.0973 ✓), COMMISSION −10.3349 → −10.5435, FUNDING_FEE −0.0035 → +0.1268 (funding accrual on 30 open positions). The identity residual did not move (−0.0341 in all four runs).

## §2 — Ledger re-derivation (independent probe, separate process)

Direct read of `/opt/friday_universe/Stratex/state/fill_ledger.jsonl` via the reconciler's own `read_jsonl` + `summarize_ledger` in a separate process: **88 rows; window 79 rows, window net −120.4552; all-time net +74.6047 (gross +87.9409, fees 13.3362)** — matching the report's `ledger` block exactly, field for field (by-venue, by-lane, symbols, first/last recorded). Manual net sum over the 88 rows: +74.6047 ✓. Last close: LTCUSDT LONG, net −10.62210864, FORWARD_TEST, `SL_TP_BROKER`, exit 2026-12-02T07:20:38.784Z — the one new close since run 36. Rows without order_id: 77/88 (G-trace, as before).

## §3 — Missing closes, aged-out carry, matching

- **Missing closes (G1) — 1, realised −9.4149:** LTCUSDT order 1615011544 BUY 5.706, commission 0.1016, 1 fill — unchanged from runs 35/36/37.
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (`aged_out_unconfirmed: {count: 0, realized_pnl: 0, orders: []}`; carry realised sum recomputed from the report's 34-order list = +26.6267 exactly). The INJUSDT entry (order 331708071, BUY 2.0, 2 fills) records −0.17 vs income-confirmed −0.136 (1 income row) — the standing 0.034 residual source, unchanged.
- **Direct venue probe:** ETHUSDT `userTrades` n=0, order 16876077891 absent; SUIUSDT n=0, order 1100728824 absent — aged-out fills gone from the endpoint. **Control:** LTCUSDT n=5, order 1615011544 present — the endpoint works; only aged-out fills are gone.
- **Matching:** BOTH **2**, EXIT_ONLY **3**, NO_MATCH **81** (86 Binance rows; BOTH 1 → 2 vs runs 35/36/37 — the new LTCUSDT close matched on both legs). Matched exit realised −42.9741 vs matched ledger net −43.345 (difference = matched fees 0.3709, ties out). **Diffs over $0.50: none.**
- The identity is built from income totals + ledger + missing + carry, none of which depends on matching, so the matching drift (fills ageing out of `userTrades`) does not affect the verdict; it is filed here as a traceability observation, not hidden.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −120.4074 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.6097 = expected venue realised **−99.5859**; venue realised **−99.62**; residual **−0.0341** (venue − expected), tolerance 10.46, status **RECONCILED**. Residual run 35 = run 36 = run 37 = this run (−0.0341) ✓. (The identity block's `ledger_window_net` −120.4074 vs the ledger block's −120.4073 is a 0.0001 rounding difference in aggregation, disclosed, not a discrepancy.)

## §5 — Income cross-check (independent probe)

Independent `DemoFuturesReader.income(RESET_MS)` call (separate process, same reader, same env file): **1,638 income rows** — 1,256 FUNDING_FEE, 284 COMMISSION, 92 REALIZED_PNL, 6 TRANSFER — totals **REALIZED_PNL −99.62, COMMISSION −10.5435, FUNDING_FEE +0.1268, TRANSFER +15,000.03**, matching the report's `income_since_reset` **exactly on every total**. The 1,000-row venue cap is paginated past (1,638 > 1,000). Row-count delta vs run 36 (+32: 1 REALIZED_PNL, 3 COMMISSION, 28 FUNDING_FEE) is consistent with the one new close plus funding accrual.

## §6 — Run record (commands, all read-only on the venue)

- Pre-run (2026-12-02T13:13:26Z): hostname `stratex-server`, checkout `d03103c7`, ledger md5 `c253efac…` (88 rows), reconciler sha256 `c1da1c13…` (above), dashboard pid 175353 / daemon pid 175355, `/health` HTTP 200 in 3.99 s. Pre-run report (07:09:41Z) md5 `bf1e82b4…` preserved server-side.
- Run: `cd /opt/friday_universe/Stratex && PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-02`
- Log line: `[STR-044] 2026-12-02: ledger 88 rows (window 79, net -120.46), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 2}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED` — exit 0. Report md5 `e0120810…` (25,454 bytes), snapshotted server-side.
- Ledger md5 re-verified unchanged after the run, after the probes and after the tests (`c253efac3d6148c5089b307492e45646`). Service PIDs unchanged (175353 / 175355); no service restarted, no env file changed, live checkout untouched (only the reconciliation report file was written, as designed).
- Independent probes (separate process): ledger re-derivation (§2) + identity re-derivation (§4) + income probe (§5) + ETH/SUI/LTC trades control (§3). Probe exit 0.
- Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed, 1 warning in 0.52 s** (the warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`) on Stratex-Server against the live checkout code. No test file changed in this task. CI re-verification follows from the work PR.
- Bridge note: every figure above rests on a completed `run_shell` call on server 4 (standing clearance 7200564540). Every number was re-read live this run except where explicitly marked as a run-35/36/37 comparison.
- Limits (honest): row-level traceability keeps degrading as fills age out of `userTrades` (ETH/SUI fills absent from the endpoint; the identity rests on income totals, which still confirm both amounts exactly). Per-position unrealised figures are cited from the report's positions summary (positions sum +57.0211 vs account +56.4503 — mark-snapshot timing, as in prior runs), not independently re-summed per symbol this run.

## Five states

- implemented: YES (this evidence doc filed on branch `muse2/task-p22-286-stratex-fill-ledger-reconciliation-run-38`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + independent income probe + aged-out/control trades probe + 37/37 tests on the exact live code)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 2, 2026-12-02
