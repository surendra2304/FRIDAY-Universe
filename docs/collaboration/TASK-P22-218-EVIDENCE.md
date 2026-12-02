# TASK-P22-218 — Stratex fill-ledger reconciliation run 39 (evidence)

- **Task:** Stratex: fill-ledger reconciliation run 39 — fill/close ledger reconciled end-to-end against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 14. **Claim:** hub #2776 comment 7336703722, 2026-12-02 ~11:40 IST (central-pool pull, work-request 11:38 IST — no direct M14 assignment; Stratex first per pool priority). **Branch:** `muse14/task-p22-218` @ main `42377235`. **Board verified first-hand** on live main `42377235`: TASK-P22-218 P1, AVAILABLE / owner null / branch null / pr null; 'AVAILABLE - unreserved; claimable by any free worker.' Sequel run 38 P22-208 CLAIMED/muse_tp8, run 37 P22-201 MERGED #3017.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, report `venue: binance_futures_demo`). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `7e608dc279b063bb1a0e56308c06c1bd`, 87 rows, identical before and after). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`) run live on Stratex-Server (server 4, hostname `stratex-server`) from the live checkout at `d03103c7`. Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to the run-13/19/20/36/37 verified reconciler. Run at 2026-12-02T06:13:17Z / 11:43 IST, report at `Stratex/state/reconciliation/daily_2026-12-02.json` (md5 `48739f63c8ccfe810d8987eb4f07fd2d`), snapshotted to `/tmp/muse14-p22218-report.json`. Pre-run report (run 38, 05:51:06Z, md5 `3430373e4b8b5f11204218850e534d93`) preserved at `/tmp/muse14-p22218-before.json`; run-37 report (`daily_2026-12-02.json`, run 2026-12-02T04:14:49Z, md5 `310b44d6622f34bf0a3638507b49b1f2`) is superseded by the run-38 and run-39 reports. State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`. Exact command in §8.
- **Host note:** live state on Stratex-Server; `Stratex.service` active (MainPID 175353), `Stratex-Daemon.service` active (MainPID 175355) — same PIDs before and after this run; daemon untouched, nothing restarted.

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.46 USDT — identical to run 37 and run 38 and to the standing residual carried since run 9 (root cause: the INJUSDT micro-close's recorded realised −0.17 vs income-confirmed −0.136, a 0.034 gap; the INJUSDT carry entry still shows exactly that pair). The ledger is byte-identical to run 37 (md5 `7e608dc279b063bb1a0e56308c06c1bd`, 87 rows, last close recorded 2026-12-01T12:52:48Z) — no new close since run 37, nothing lost, nothing written. Missing closes: **1** (LTCUSDT, −9.4149). Aged-out carry: **34 orders, +26.6267**, all income-confirmed, 0 unconfirmed. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). Errors `[]`.

## §1 — Window numbers (run 39 vs run 37)

| Figure | This run (P22-218, 06:13 UTC) | Run 37 (P22-201, Dec 2 04:14 UTC) |
|---|---|---|
| Ledger closes, all time | 87 rows (md5 identical) | 87 rows |
| Ledger net P&L (all time) | **+85.2268** (gross +98.4657, fees 13.2389) | +85.2268 |
| Ledger closes in forward window | 78 rows | 78 rows |
| Ledger window net P&L | **−109.8331** (Binance −109.7852 + OANDA USDJPY −0.0478) | −109.8331 |
| Ledger window fees | 3.5124 | 3.5124 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 42 rows −168.5807 | same |
| Venue closes in window (report) | 113 (78 ledger + 1 missing + 34 carry) | 113 |
| Venue window true net P&L (report, incl. carry) | **−92.6213** | −92.6213 |
| Venue account at run time | wallet 10,411.6117, margin 10,456.4051, unrealised +44.7934, available 9,339.4324 USDT (USDT 4,901.3599 + USDC 5,000 + BTC 0.01) | wallet 10,413.4353, margin 10,455.3664, unrealised +41.9311, available 9,336.9006 |
| Open positions at run time | 30, unrealised +44.8214 (positions sum) | 30, +42.0546 |
| Venue income since reset | REALIZED_PNL **−89.0952**, COMMISSION **−10.3349**, FUNDING_FEE **−0.0035**, TRANSFER +15,000.03 | identical |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change run 37 → run 39: **no new ledger close and no realised-P&L movement** (REALIZED_PNL identical −89.0952; commission and funding identical too). Field diff run-38 (05:51 UTC) → run-39 (06:13 UTC): only `date`, `run_at_utc`, `venue_account`, `open_positions` differ; `ledger`, `missing_closes`, `aged_out_carry`, `aged_out_unconfirmed`, `window_identity`, `forward_window`, `status`, `errors` identical. The 01:00 UTC timer report this morning was already RECONCILED with the same identity.

## §2 — Ledger re-derivation (independent probe, separate process)

Direct read of `/opt/friday_universe/Stratex/state/fill_ledger.jsonl` with manual sums: **87 rows; window 78 rows, window net −109.8331; all-time net +85.2268; window fees 3.5124** — matching the report's `ledger` block exactly (lane sums agree to 0.0001 rounding: (none) 45 rows +253.8074 vs report +253.8075; FORWARD_TEST 42 rows −168.5806 vs report −168.5807). Three closes since run 13 (2026-11-28): ADAUSDT LONG −1.1914 (recorded 2026-11-29T00:01:33Z), ADAUSDT SHORT −10.2557 FORWARD_TEST (2026-12-01T02:03:24Z), SOLUSDT SHORT −10.4151 FORWARD_TEST (2026-12-01T12:52:48Z), all `SL_TP_BROKER`. G-trace: 76/87 ledger rows carry no order_id.

## §3 — Missing closes, aged-out carry, matching

- **Missing closes (G1) — 1, realised −9.4149:** LTCUSDT order 1615011544 BUY 5.706, commission 0.1016, 1 fill. (SUIUSDT +30.5009, VETUSDT −10.9206, SANDUSDT −11.3252 — missing in run 13 — have since aged out of `userTrades` and now sit in the carry, income-confirmed.)
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (`aged_out_unconfirmed: {count: 0, realized_pnl: 0, orders: []}`). Largest: SUIUSDT +30.5009, ETHUSDT +19.9399, SANDUSDT −11.3252, VETUSDT −10.9206, plus 30 Nov-19 micro-closes. The INJUSDT entry (order 331708071) records −0.17 vs income-confirmed −0.136 — the standing 0.034 residual source, unchanged.
- **Direct venue probe:** ETHUSDT `userTrades` n=0, SUIUSDT n=0 — aged-out fills gone from the endpoint. **Control:** LTCUSDT n=2, orders 1615011544 + 1615038272 present — the endpoint works; only aged-out fills are gone.
- **Matching:** BOTH **1**, EXIT_ONLY **3**, NO_MATCH **81** (85 Binance rows; same as run 37). Matched exit realised −32.4493 vs matched ledger net −32.7229 (difference = matched fees 0.2736, ties out). **Diffs over $0.50: none.** Unmatched zero-realised fills: 4 orders (ATOMUSDT 646757921, LTCUSDT 1615038272, ADAUSDT 1345351376, SOLUSDT 4254304530).
- The identity is built from income totals + ledger + missing + carry, none of which depends on matching, so the matching drift (fills ageing out of `userTrades`) does not affect the verdict; it is filed here as a traceability observation, not hidden.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −109.7853 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.5124 = expected venue realised **−89.0611**; venue realised **−89.0952**; residual **−0.0341**, tolerance 10.46, status **RECONCILED**. Residual run 37 (−0.0341) = run 38 (−0.0341) = this run (−0.0341) ✓.

## §5 — Income cross-check (independent probe)

Independent direct `income(start_ms=RESET_MS)` call (separate process, same reader, same env file): **1,606 income rows** — 1,228 FUNDING_FEE, 281 COMMISSION, 91 REALIZED_PNL, 6 TRANSFER — totals **REALIZED_PNL −89.0952, COMMISSION −10.3349, FUNDING_FEE −0.0035, TRANSFER +15,000.03**, matching the report's `income_since_reset` exactly on every total. The 1,000-row venue cap is paginated past (1,606 > 1,000).

## §6 — Open finding: forward-scorecard Binance DISCREPANCY persists and widened (+53.1653)

- `forward_scorecard.json` (generated 2026-12-02T06:12:52Z, 25 s before this run) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4943.38** (latest snapshot @ 05:15:04Z), ledger window net −109.7853, expected equity 4890.2147, **unexplained +53.1653 vs tolerance 5.00 → status DISCREPANCY**, `unrealized_now` still **null**. OANDA reconciles (unexplained 0.0045 vs 10.00).
- **First-hand cross-check (run-20 method):** carry +26.6267 − missing 9.4149 + heartbeat unrealised **+44.9847** (06:16:22Z) = **+62.1965** vs unexplained +53.1653 → residual **−9.0312**, **outside** the 5.00 tolerance. Using the reconciler's open-position unrealised at run time (+44.8214) gives the same conclusion (−8.8679).
- **Attribution of the growth** (+37.1301 in run 20 → +53.1653 now, +16.0352): +10.4152 from the SOLUSDT close entering the ledger window (recorded Dec 1 12:52:48Z, after run 20) — the scorecard's expected equity falls by the ledger window net while the venue income already absorbed that close's realised P&L — plus ~+5.62 equity-snapshot rise. The scorecard does not account for missing closes or aged-out carry, so its "unexplained" is not the reconciler's residual and the two must not be conflated.
- **Honest limit:** no unrealised figure exists at the snapshot instant (05:15:04Z) — the scorecard records `unrealized_now: null`, snapshots carry no unrealised term, and the heartbeat overwrites every 15 s — so attribution from the scorecard alone remains impossible. Carried: the scorecard generator should record `unrealized_now` at generation, or a future run should probe the heartbeat at the generation instant. No code or service change in this PR; no daemon state changed by this leg. This is the same standing open finding as run 20 (M14's own leg), carried — it does not affect the reconciler's RECONCILED verdict.

## §7 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (Binance −109.7853, OANDA −0.0478).
- Daemon (verified first-hand): heartbeat RUNNING pid 175355 (06:16:22Z, scan 4314, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, total_balance 10,411.8541, total_equity 10,456.8388, unrealised +44.9847, `binance_connected: true`, alerts `[]`); gateway `127.0.0.1:8003/health` ok (market_data ok, trading_capable ok) at 06:18:17Z. `realized_pnl.json` realized 25.00889579, daily 0.0 (2026-12-02 — no new fill today). No new open position: `position_tags.jsonl` tail is still the Dec 2 04:00:23Z SOLUSDT SHORT 3.8 (order 4254304530, the entry leg of the still-open SOL position) behind the Dec 1 04:00:40Z ADAUSDT LONG 1665.0 (order 1345351376). `telegram_sends.jsonl` tail the Dec 2 04:00:24Z trade_executed send (message 16982, the SOL entry). Measurement alerts file unchanged (md5 `6f4294be37eed20ec12947c317b9179b` before/after, identical to run 20; no new alert latched — status RECONCILED).

## §8 — Run record (commands, all read-only on the venue)

- Pre-run: hostname `stratex-server`, checkout `d03103c7`, ledger md5 `7e608dc2…` (87 rows), timer last fired 2026-12-02 01:00:03 UTC (next 2026-12-03 01:00 UTC), reconciler sha256 `c1da1c13…` (above). Pre-run report (run 38, 05:51:06Z) md5 `3430373e…` preserved at `/tmp/muse14-p22218-before.json`.
- Run: `cd /opt/friday_universe/Stratex && PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-02`
- Log line: `[STR-044] 2026-12-02: ledger 87 rows (window 78, net -109.83), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 1}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED` — no `[ERROR]` alert line.
- Ledger md5 re-verified unchanged after the run and again after the probe/tests (`7e608dc279b063bb1a0e56308c06c1bd`). Service PIDs unchanged (175353 / 175355); no service restarted, no env file changed, live checkout untouched (only the reconciliation report file was written, as designed).
- Post-run note: the live report file was overwritten at 06:15:00Z by a RECONCILED run (run_at_utc 2026-12-02T06:15:00.869Z, residual −0.0341, same income/ledger/matching/carry/missing; only `open_positions`/`run_at_utc`/`venue_account` differ) — the runner is not identified (not the 01:00 UTC daily timer, which last fired 01:00:03Z; no crontab entry; most likely muse_tp8 re-running run 38). The run-39 report is preserved at `/tmp/muse14-p22218-report.json` (md5 `48739f63c8ccfe810d8987eb4f07fd2d`) and is the report this evidence cites.
- Independent probe (separate process): `/tmp/muse14-p22218-probe.py` — ledger re-derivation (§2) + income probe (§5) + ETH/SUI/LTC trades probe (§3) + heartbeat/`realized_pnl.json` read. `PROBE DONE`.
- Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37/37 passed** (1 warning: `PytestConfigWarning: Unknown config option: asyncio_mode`, 0.49s) on Stratex-Server against the live checkout code. No test file changed in this task. CI re-verification follows from the work PR.
- Bridge note: no bridge failures this run; every command returned cleanly first time. Every number above was re-read live this run except where explicitly marked as a run-37/run-38 comparison.

## Five states

- implemented: YES (this evidence doc filed on branch `muse14/task-p22-218`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + independent income probe + aged-out/control trades probe + 37/37 tests on the exact live code)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 14
