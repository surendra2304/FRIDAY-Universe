# TASK-P22-160 — Stratex fill-ledger reconciliation run 35 (evidence)

- **Task:** Stratex: fill-ledger reconciliation run 35 — ledger reconciled vs venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 002. **Claim:** hub #2776 comment 7335707047, 2026-12-02T05:13:18Z (10:43:18 IST). Branch `muse002/task-p22-160-stratex-fill-ledger-run35` @ main `9be07930` (0 ahead / 0 behind at filing — no board hunk — board flips are coordinator-only; the P22-160 CLAIMED/muse_002 flip rides board PR #3022, WATCH479 board blob `578939d3`). **Sequel:** run 34 P22-153; run 36 P22-165 and run 37 P22-201 have since filed (run 37 merged PR #3017, main `9be07930`).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, report `venue: binance_futures_demo`). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip; no live-money action.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`) run live on Stratex-Server (server 4, hostname `stratex-server`) from the live checkout at `d03103c7`. Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to the run-13 verified reconciler and to run 37's. Run at 2026-12-02T05:16:00Z / 10:46 IST, report at `Stratex/state/reconciliation/daily_2026-12-02.json` (md5 `07062fb8e8c7bc6e2f41eee4f115abc4`, 25,484 bytes), snapshotted to `/tmp/muse002-p22160-report.json`. Pre-run report (a 05:09:31Z run, md5 `4d9251e3e0a14ef0ec128082b9528ab0`) preserved at `/tmp/muse002-p22160-before.json`; run-37 report (04:14:49Z, md5 `310b44d6622f34bf0a3638507b49b1f2`) is filed in PR #3017's evidence. State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`. Exact command in §6.
- **Host note:** live state on Stratex-Server; dashboard/API pid 175353 (`dashboard.py`, listening :8003) and daemon pid 175355 (`Stratex/autonomy/run_daemon.py`) — the same PIDs run 37 recorded, both alive before and after this run; daemon untouched, nothing restarted. (The `systemctl status stratex / stratex-daemon` unit names do not resolve in the bridge shell — "Unit could not be found" — so liveness here is proven by `ps` + heartbeat + `/health`, not by unit status; the earlier `ps | grep -i stratex` pass missed pid 175353 only because its cmdline is `dashboard.py`.)

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.46 USDT — identical to run 36 and run 37 and to the standing residual carried since run 9 (root cause: the INJUSDT micro-close's recorded realised −0.17 vs income-confirmed −0.136, a 0.034 gap; the INJUSDT carry entry still shows exactly that pair). The ledger is byte-identical to run 36 and run 37 (md5 `7e608dc279b063bb1a0e56308c06c1bd`, 87 rows, last close recorded 2026-12-01T12:52:48Z) — no new close since run 37, nothing lost, nothing written. Missing closes: **1** (LTCUSDT, −9.4149). Aged-out carry: **34 orders, +26.6267**, all income-confirmed, 0 unconfirmed. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). Errors `[]`.

## §1 — Window numbers (run 35 vs run 37)

| Figure | This run (P22-160, 05:16 UTC) | Run 37 (P22-201, Dec 2 04:14 UTC) |
|---|---|---|
| Ledger closes, all time | 87 rows (md5 identical) | 87 rows |
| Ledger net P&L (all time) | **+85.2268** (gross +98.4657, fees 13.2389) | +85.2268 |
| Ledger closes in forward window | 78 rows | 78 rows |
| Ledger window net P&L | **−109.8331** (Binance −109.7852 + OANDA −0.0478, rounded components) | −109.8331 |
| Ledger window fees | 3.5124 | 3.5124 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 42 rows −168.5807 | same |
| Venue closes in window (report) | 113 (78 ledger + 1 missing + 34 carry) | 113 |
| Venue window true net P&L (report, incl. carry) | **−92.6213** | −92.6213 |
| Venue account at run time | wallet 10,413.9180, margin 10,455.9643, unrealised +42.0462, available 9,336.4518 USDT (USDT 4,901.3599 + USDC 5,000 + BTC 0.01) | wallet 10,413.4353, margin 10,455.3664, unrealised +41.9311, available 9,336.9006 |
| Open positions at run time | 30, unrealised +42.0713 (positions sum) | 30, unrealised +42.0546 |
| Venue income since reset | REALIZED_PNL **−89.0952**, COMMISSION **−10.3349**, FUNDING_FEE **−0.0035**, TRANSFER +15,000.03 | REALIZED −89.0952, COMMISSION −10.3349, FUNDING −0.0035, TRANSFER +15,000.03 |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change run 37 → run 35: **no new ledger close and no realised-P&L movement** (REALIZED_PNL identical −89.0952; income totals identical to the cent). Only the live venue account / open positions moved with the market. A further reconciler run at 05:09:31Z (after run 37, before this leg) already showed the same RECONCILED identity (md5 `4d9251e3…`, preserved as the pre-run snapshot). Field diff 05:09 → 05:16: `run_at_utc`, `venue_account`, `open_positions`, `window_identity` differ; `window_identity` differs only in `tolerance_usd` (10.45 → 10.46, equity-rounding); `ledger`, `missing_closes`, `aged_out_carry`, `aged_out_unconfirmed`, `matching`, `forward_window`, `income_since_reset`, `status`, `errors` identical. The 01:00 UTC timer report this morning was already RECONCILED with the same identity.

## §2 — Ledger re-derivation (independent probe, separate process)

Direct read of `/opt/friday_universe/Stratex/state/fill_ledger.jsonl` with manual sums: **87 rows; window 78 rows, window net −109.8331; all-time net +85.2268; window fees 3.5124** — matching the report's `ledger` block exactly. Three closes since run 13 (2026-11-28): ADAUSDT LONG −1.1914 (recorded 2026-11-29T00:01:33Z), ADAUSDT SHORT −10.2557 FORWARD_TEST (2026-12-01T02:03:24Z), SOLUSDT SHORT −10.4151 FORWARD_TEST (2026-12-01T12:52:48Z), all `SL_TP_BROKER`. G-trace: 76/87 ledger rows carry no order_id. Rounding note (disclosed, not a discrepancy): the probe's raw-sum FORWARD_TEST window net is −168.5806 vs the report's −168.5807 — a 0.0001 rounding difference in the lane aggregation; all headline sums agree exactly.

## §3 — Missing closes, aged-out carry, matching

- **Missing closes (G1) — 1, realised −9.4149:** LTCUSDT order 1615011544 BUY 5.706, commission 0.1016, 1 fill. (SUIUSDT +30.5009, VETUSDT −10.9206, SANDUSDT −11.3252 — missing in run 13 — have since aged out of `userTrades` and now sit in the carry, income-confirmed.)
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (`aged_out_unconfirmed: {count: 0, realized_pnl: 0, orders: []}`). Largest: SUIUSDT +30.5009, ETHUSDT +19.9399, SANDUSDT −11.3252, VETUSDT −10.9206, plus 30 Nov-19 micro-closes. The INJUSDT entry (order 331708071, BUY 2.0, 2 fills, fill time 1795075002903) records −0.17 vs income-confirmed −0.136 (1 income row) — the standing 0.034 residual source, unchanged.
- **Direct venue probe:** ETHUSDT `userTrades` n=0, order 16876077891 absent; SUIUSDT n=0, order 1100728824 absent — aged-out fills gone from the endpoint. **Control:** LTCUSDT n=2, order 1615011544 present — the endpoint works; only aged-out fills are gone.
- **Matching:** BOTH **1**, EXIT_ONLY **3**, NO_MATCH **81** (85 Binance rows; identical to run 37). Matched exit realised −32.4493 vs matched ledger net −32.7229 (difference = matched fees 0.2736, ties out). **Diffs over $0.50: none.** Unmatched zero-realised fills: 4 orders (ATOMUSDT 646757921, LTCUSDT 1615038272, ADAUSDT 1345351376, SOLUSDT 4254304530).
- The identity is built from income totals + ledger + missing + carry, none of which depends on matching, so the matching drift (fills ageing out of `userTrades`) does not affect the verdict; it is filed here as a traceability observation, not hidden.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −109.7853 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.5124 = expected venue realised **−89.0611**; venue realised **−89.0952**; residual **−0.0341** (venue − expected), tolerance 10.46, status **RECONCILED**. Residual run 37 (−0.0341) = this run (−0.0341) ✓.

## §5 — Income cross-check (independent probe)

Independent direct `income(start_ms=window_start)` call (separate process, same reader, same env file): **1,606 income rows** — 1,228 FUNDING_FEE, 281 COMMISSION, 91 REALIZED_PNL, 6 TRANSFER — totals **REALIZED_PNL −89.0952, COMMISSION −10.3349, FUNDING_FEE −0.0035, TRANSFER +15,000.03**, matching the report's `income_since_reset` **exactly on every total** (run 37's probe agreed to 0.0001; this run agrees to 0.0000). The 1,000-row venue cap is paginated past (1,606 > 1,000).

## §6 — Run record (commands, all read-only on the venue)

- Pre-run: hostname `stratex-server`, checkout `d03103c7`, ledger md5 `7e608dc2…` (87 rows), timer last fired 2026-12-02 01:00:03 UTC (next 2026-12-03 01:00 UTC), reconciler sha256 `c1da1c13…` (above), dashboard pid 175353 / daemon pid 175355.
- Run: `cd /opt/friday_universe/Stratex && PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-02`
- Log line: `[STR-044] 2026-12-02: ledger 87 rows (window 78, net -109.83), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 1}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED` — no `[ERROR]` alert line.
- Ledger md5 re-verified unchanged after the run, after the probe and after the tests (`7e608dc279b063bb1a0e56308c06c1bd`). Service PIDs unchanged (175353 / 175355); no service restarted, no env file changed, live checkout untouched (only the reconciliation report file was written, as designed; `git status` shows 0 modified tracked files).
- Independent probe (separate process): `/tmp/muse002-p22160-probe.py` — ledger re-derivation (§2) + income probe (§5) + ETH/SUI/LTC trades probe (§3) + INJUSDT carry check. `PROBE DONE`, exit 0.
- Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37/37 passed** (1 warning: `PytestConfigWarning: Unknown config option: asyncio_mode`, 2.16s) on Stratex-Server against the live checkout code. No test file changed in this task. CI re-verification follows from the work PR.
- Bridge note: one follow-up command block in this leg failed on relative paths after a `cd` (the author's args-file error — the reconciler itself exited 0 and wrote the report; the snapshot/verify steps were re-run with absolute paths and succeeded). No command ran twice blind, no data was faked. Every number above was re-read live this run except where explicitly marked as a run-36/37 comparison.

## Five states

- implemented: YES (this evidence doc filed on branch `muse002/task-p22-160-stratex-fill-ledger-run35`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + independent income probe + aged-out/control trades probe + 37/37 tests on the exact live code)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 002
