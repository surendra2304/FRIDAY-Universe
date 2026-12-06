# TASK-P22-165 — Stratex fill-ledger reconciliation run 36 (evidence)

- **Task:** Stratex: fill-ledger reconciliation run 36 — ledger reconciled vs venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 9. **Assignment:** Burn Enforcer 10:48 (hub #2776 comment 7335925613); WATCH481 (7336248790) confirms P22-165/M9 head. **Claim:** hub #2776 comment 7335988456, 2026-12-02T05:29:28Z. Branch `muse9/task-p22-165` created @ then-main `8899b93c`, fast-forwarded to live main `0a67f7808ddecd40e4c10b4d6678ecaf25576f6f` (refs API, force=false, read back) before this filing — merge-base = `0a67f780`. No board hunk — board flips are coordinator-only (ruling 7200564540 §3); board on main reads TASK-P22-165 CLAIMED / muse_9 / P1.
- **Run-number lineage (stated plainly, no unilateral renumbering):** run numbers in this series do not match execution order, verified first-hand from merged evidence on main this run. Run 34 was double-drafted (TASK-P22-153, Muse 4, still CLAIMED on the board; TASK-P22-176, Muse 2, MERGED PR #2997) — the P22-153/176 numbering conflict ruling is still owed (WATCH481 §5). Run 35 (TASK-P22-160, Muse 002, PR #3025, now merged) executed 2026-12-02T05:16:00Z and run 37 (TASK-P22-201, Muse 7, PR #3017 merged) executed 2026-12-02T04:14:49Z — both before this run 36 execution (2026-12-02T06:15:00Z). Run 38 (TASK-P22-208, Muse TP8, PR #3036) and run 39 (TASK-P22-218, Muse 14, hub 7336703722) are claimed in parallel. P22-201's evidence table labels a 2026-12-01T15:51:54Z daily report as "Run 36 (P22-165)" — that report predates this task's claim and is not a filed P22-165 evidence; this document is the run-36 filing of record. Coordinator ruling on the run-34 duplicate (and on run-number vs execution-order drift generally) remains owed; this run does not renumber anything.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, report `venue: binance_futures_demo`). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip; no live-money action. No service started, restarted or stopped.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`) run live on Stratex-Server (server 4, hostname `stratex-server`) from the live checkout at `d03103c7439edd496aeb02e673b49b2b724b7474`. Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 35/37 and to the run-13 verified reconciler. Run at 2026-12-02T06:15:00Z / 11:45 IST, report at `Stratex/state/reconciliation/daily_2026-12-02.json` (md5 `4c729160fcd29eb1e55cae9f0a98a12a`, 25,470 bytes), snapshotted to `/tmp/muse9-p22165-report.json`. Pre-run report (a 06:13:17Z run, md5 `48739f63c8ccfe810d8987eb4f07fd2d`, landed between run 35's 05:16 run and this leg — unattributed here, plausibly a parallel run-38/39 leg) preserved at `/tmp/muse9-p22165-before.json`. State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`. Exact command in §6.
- **Host note:** live state on Stratex-Server; dashboard/API pid 175353 (`dashboard.py`, :8003) and daemon pid 175355 (`Stratex/autonomy/run_daemon.py`) — the same PIDs runs 35/37 recorded, both alive before and after this run (uptime 1-00:09:03 at the post-run check); daemon untouched, nothing restarted. Daemon heartbeat at 06:14:30Z: RUNNING, scan 4310, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 open positions, `binance_connected: true`, no venue/measurement alerts. Gateway `127.0.0.1:8003/health` returned HTTP 200 in 4.18s.

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.46 USDT — identical to runs 35 and 37 and to the standing residual carried since run 9 (root cause: the INJUSDT micro-close's recorded realised −0.17 vs income-confirmed −0.136, a 0.034 gap; the INJUSDT carry entry still shows exactly that pair). The ledger is byte-identical to runs 35/37 (md5 `7e608dc279b063bb1a0e56308c06c1bd`, 87 rows, last close recorded 2026-12-01T12:52:48Z) — no new close since run 35, nothing lost, nothing written. Missing closes: **1** (LTCUSDT, −9.4149). Aged-out carry: **34 orders, +26.6267**, all income-confirmed, 0 unconfirmed. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). Errors `[]`.

## §1 — Window numbers (run 36 vs runs 35/37)

| Figure | This run (P22-165, 06:15 UTC) | Run 35 (P22-160, 05:16 UTC) | Run 37 (P22-201, 04:14 UTC) |
|---|---|---|---|
| Ledger closes, all time | 87 rows (md5 identical) | 87 rows | 87 rows |
| Ledger net P&L (all time) | **+85.2268** (gross +98.4657, fees 13.2389) | +85.2268 | +85.2268 |
| Ledger closes in forward window | 78 rows | 78 rows | 78 rows |
| Ledger window net P&L | **−109.8331** (Binance −109.7852 + OANDA −0.0478, rounded components) | −109.8331 | −109.8331 |
| Ledger window fees | 3.5124 | 3.5124 | 3.5124 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 42 rows −168.5807 | same | same |
| Venue closes in window (report) | 113 (78 ledger + 1 missing + 34 carry) | 113 | 113 |
| Venue window true net P&L (report, incl. carry) | **−92.6213** | −92.6213 | −92.6213 |
| Venue account at run time | wallet 10,411.3045, margin 10,456.6585, unrealised +45.3541, available 9,339.7456 USDT (USDT 4,901.3599 + USDC 5,000 + BTC 0.01) | wallet 10,413.9180, margin 10,455.9643, unrealised +42.0462, available 9,336.4518 | wallet 10,413.4353, margin 10,455.3664, unrealised +41.9311, available 9,336.9006 |
| Open positions at run time | 30, unrealised +45.3929 (positions sum) | 30, unrealised +42.0713 | 30, unrealised +42.0546 |
| Venue income since reset | REALIZED_PNL **−89.0952**, COMMISSION **−10.3349**, FUNDING_FEE **−0.0035**, TRANSFER +15,000.03 | REALIZED −89.0952, COMMISSION −10.3349, FUNDING −0.0035, TRANSFER +15,000.03 | same |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` | `[]` |

Change run 35 → this run: **no new ledger close and no realised-P&L movement** (REALIZED_PNL identical −89.0952; income totals identical to the cent). Only the live venue account / open positions moved with the market (unrealised +42.07 → +45.39 positions sum). Field diff pre-run (06:13) → this run (06:15): identity-critical blocks (`ledger`, `window_identity`, `missing_closes`, `aged_out_carry`, `matching`, `forward_window`, `income_since_reset`, `status`, `errors`) identical; only `run_at_utc`, `venue_account`, `open_positions` moved with mark prices.

## §2 — Ledger re-derivation (independent probe, separate process)

Direct read of `/opt/friday_universe/Stratex/state/fill_ledger.jsonl` with manual sums: **87 rows; window 78 rows, window net −109.8331; all-time net +85.2268 (gross +98.4657, fees 13.2389); window fees 3.5124** — matching the report's `ledger` block exactly. Three closes since run 13 (2026-11-28): ADAUSDT LONG −1.1914 (recorded 2026-11-29T00:01:33Z), ADAUSDT SHORT −10.2557 FORWARD_TEST (2026-12-01T02:03:24Z), SOLUSDT SHORT −10.4151 FORWARD_TEST (2026-12-01T12:52:48Z), all `SL_TP_BROKER`. G-trace: 76/87 ledger rows carry no order_id. Rounding note (disclosed, not a discrepancy): the probe's raw-sum lane nets are (none) +253.8074 / FORWARD_TEST −168.5806 vs the report's +253.8075 / −168.5807 — 0.0001 rounding in lane aggregation; all headline sums agree exactly.

## §3 — Missing closes, aged-out carry, matching

- **Missing closes (G1) — 1, realised −9.4149:** LTCUSDT order 1615011544 BUY 5.706, commission 0.1016, 1 fill. (SUIUSDT +30.5009, VETUSDT −10.9206, SANDUSDT −11.3252 — missing in run 13 — have since aged out of `userTrades` and now sit in the carry, income-confirmed.)
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (`aged_out_unconfirmed: {count: 0, realized_pnl: 0, orders: []}`; carry realised sum recomputed from the report's order list = +26.6267 exactly). Largest: SUIUSDT +30.5009, ETHUSDT +19.9399, SANDUSDT −11.3252, VETUSDT −10.9206, plus 30 Nov-19 micro-closes. The INJUSDT entry (order 331708071, BUY 2.0, 2 fills, fill time 1795075002903) records −0.17 vs income-confirmed −0.136 (1 income row) — the standing 0.034 residual source, unchanged.
- **Direct venue probe:** ETHUSDT `userTrades` n=0, order 16876077891 absent; SUIUSDT n=0, order 1100728824 absent — aged-out fills gone from the endpoint; income within ±5 min of the recorded fill times still confirms both exactly (SUI +30.5009 over 1 row; ETH +19.9399 over 2 rows). **Control:** LTCUSDT n=2, order 1615011544 present — the endpoint works; only aged-out fills are gone. INJUSDT spot check: this probe's ±5-min income window catches 2 rows summing −0.17 (the recorded figure); the report's tighter income confirmation is 1 row at −0.136 — a window-width difference in the probe, disclosed here, not a discrepancy in the identity.
- **Matching:** BOTH **1**, EXIT_ONLY **3**, NO_MATCH **81** (85 Binance rows; identical to runs 35/37). Matched exit realised −32.4493 vs matched ledger net −32.7229 (difference = matched fees 0.2736, ties out). **Diffs over $0.50: none.** Unmatched zero-realised fills: 4 orders (ATOMUSDT 646757921, LTCUSDT 1615038272, ADAUSDT 1345351376, +1 further order in the report's list).
- The identity is built from income totals + ledger + missing + carry, none of which depends on matching, so the matching drift (fills ageing out of `userTrades`) does not affect the verdict; it is filed here as a traceability observation, not hidden.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −109.7853 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.5124 = expected venue realised **−89.0611**; venue realised **−89.0952**; residual **−0.0341** (venue − expected), tolerance 10.46, status **RECONCILED**. Residual run 35 (−0.0341) = run 37 (−0.0341) = this run (−0.0341) ✓.

## §5 — Income cross-check (independent probe)

Independent direct `income(RESET_MS)` call (separate process, same reader, same env file): **1,606 income rows** — 1,228 FUNDING_FEE, 281 COMMISSION, 91 REALIZED_PNL, 6 TRANSFER — totals **REALIZED_PNL −89.0952, COMMISSION −10.3349, FUNDING_FEE −0.0035, TRANSFER +15,000.03**, matching the report's `income_since_reset` **exactly on every total**. The 1,000-row venue cap is paginated past (1,606 > 1,000).

## §6 — Run record (commands, all read-only on the venue)

- Pre-run (2026-12-02T06:14:43Z): hostname `stratex-server`, checkout `d03103c7`, ledger md5 `7e608dc2…` (87 rows), reconciler sha256 `c1da1c13…` (above), dashboard pid 175353 / daemon pid 175355, heartbeat RUNNING scan 4310, `/health` HTTP 200 in 4.18s. Pre-run report md5 `48739f63…` (06:13:17Z run) preserved at `/tmp/muse9-p22165-before.json`.
- Run: `cd /opt/friday_universe/Stratex && PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-02`
- Log line: `[STR-044] 2026-12-02: ledger 87 rows (window 78, net -109.83), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 1}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED` — exit 0, no `[ERROR]` alert line. Report md5 `4c729160fcd29eb1e55cae9f0a98a12a` (25,470 bytes), snapshotted at `/tmp/muse9-p22165-report.json` (md5s match).
- Ledger md5 re-verified unchanged after the run, after the probes and after the tests (`7e608dc279b063bb1a0e56308c06c1bd`). Service PIDs unchanged (175353 / 175355); no service restarted, no env file changed, live checkout untouched (only the reconciliation report file was written, as designed; `git status` shows only pre-existing untracked paths, 0 modified tracked files).
- Independent probes (separate processes): `/tmp/muse9-p22165-report-probe.py` (report fields for this run + pre-run) and `/tmp/muse9-p22165-probe.py` (ledger re-derivation §2 + income probe §5 + ETH/SUI/LTC trades probe + INJUSDT check §3). `PROBE DONE`, exit 0. Sources kept at `~/workspace/friday-bridge/p22165_{preflight,run,report_probe,probe,probes_run,ff}.py` (Muse 9 workspace).
- Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed, 1 warning in 1.13s** (the warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`) on Stratex-Server against the live checkout code. No test file changed in this task. CI re-verification follows from the work PR.
- Bridge note: no outage this leg; every figure above rests on a completed `run_shell` call on server 4 (standing clearance 7200564540). One probe import error (`WINDOW_START` → `FORWARD_WINDOW_START_MS`) was caught and fixed before any figure was taken; no command ran twice blind, no data was faked. Every number above was re-read live this run except where explicitly marked as a run-35/37 comparison.
- Limits (honest): row-level traceability keeps degrading as fills age out of `userTrades` (ETH/SUI fills now absent from the endpoint; the identity rests on income totals, which still confirm both amounts exactly). The 06:13:17Z intervening report is unattributed in this filing. Per-position unrealised figures are cited from the report's positions summary (positions sum +45.3929 vs account +45.3541 — mark-snapshot timing, as in prior runs), not independently re-summed per symbol this run.

## Five states

- implemented: YES (this evidence doc filed on branch `muse9/task-p22-165`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + independent income probe + aged-out/control trades probe + 37/37 tests on the exact live code)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 9, 2026-12-02
