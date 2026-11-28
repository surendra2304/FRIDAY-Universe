# TASK-STR-121 — CHECKPOINT 2: live reconciliation run (Binance +77.74 discrepancy)

- **Task:** Stratex: investigate Binance +77.74 discrepancy — closes UNVERIFIED (coordinator direction hub #2045 #1664).
- **Owner:** Muse 20. **Claim:** hub #2045 comment 7242166452, 2026-11-28 ~21:50 IST, per WATCH280 §C (hub 7241921351); confirmed by Burn Enforcer 21:43 §C (hub 7242081732).
- **Branch:** `muse20/task-str-121` from main `b44b94f9`. No board hunk (coordinator-only flips, ruling 7200564540 §3). Checkpoint 1: commit `5361f10e`.
- **Re-baseline:** run-20 evidence landed on main (TASK-STR-120-EVIDENCE.md, sha `cb2c0e8b`, 22,598 bytes, md5 `dd2b0850…`); run 20 is the new baseline per checkpoint 1. Main tip at run time `0704651a` (merge PR #2388).

## Live leg — executed this run (Stratex-Server, server 4, bridge run_shell, read-only, demo only, standing clearance 7200564540)

- Pre-run snapshot: live `daily_2026-11-28.json` md5 `0f70233b…` = run 20's report (RECONCILED, 16:48 UTC), preserved at `/tmp/muse20-str121-before.json`.
- Reconciler: merged STR-044 `daily_fill_ledger_reconciliation.py` from a fresh extract of main `0704651a`; sha256 `c1da1c13…` byte-identical to runs 9–20. Test file sha256 `fa083128…` identical to runs 9–20.
- Run 2026-11-28T19:09:40Z, exit 0. Report md5 `52ddea29…`, snapshotted `/tmp/muse20-str121-report.json`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py` — **37 passed, 1 warning** (pre-existing PytestConfigWarning).
- Services untouched: `Stratex.service` active, `Stratex-Daemon.service` active (before and after). Live checkout still `3db55adf`; daemon not touched; no order placed, cancelled or modified; ledger never written.

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0341 USDT** vs tolerance 10.51 — identical to runs 9–20 to the cent. Ledger byte-identical (md5 `33ccec26…`, 84 rows, last close 2026-11-27T02:26:41Z). **No material delta vs run 20:** missing 2 (−20.74), carry 33 (+37.95), matching BOTH 4 / EXIT_ONLY 6 / NO_MATCH 72, matched sums −103.9718 / −104.7484, `diffs_over_0.5: []` — all identical to run 20. The VETUSDT close moved missing → carry between run 19 and run 20, not this run.

## Root cause of the +77.74 — PROVEN, closes to $0.001

The scorecard's `expected = baseline + ledger_net` omits real equity components, and with no live probe it cannot subtract open-position unrealised P&L. Live re-derivation at 19:09 UTC (scorecard re-run with a live-probe JSON from the reconciler's account read): baseline 5000.00, current 4997.5456, ledger net −87.9231, unrealised_now +73.0813, unexplained +85.4687, **unexplained_ex_unrealized +12.3874**. The +12.3874 decomposes exactly: carry +37.9519, missing −20.7401, window fees +3.3171, post-reset funding +1.1003, post-reset commissions −9.2068, residual −0.0341 = **+12.3883** (0.0009 rounding). The coordinator's 14:48 UTC +77.74 reconstructs the same way (current 4989.82 = the 14:32 snapshot; unrealised then +65.53; ex-unrealised +12.21 = carry +48.87, missing −31.66, fees +3.32, funding +0.93, commissions −9.21, residual −0.03). **No money is missing: the ledger ties to venue income to the cent; the +77.74 is a measurement-formula gap, not a loss.** Full proof in TASK-STR-121-EVIDENCE.md §3.

## Close verification (independent probe, separate process)

- Missing closes 2, both present on the venue: SANDUSDT 340506462, LTCUSDT 1615011544 (userTrades + allOrders present).
- Carry 33, all income-confirmed, 0 unconfirmed: VET/SUI/ETH aging re-proven first-hand (order absent from both `userTrades` and `allOrders`); income sums exact: VET −10.9206 (1 row), SUI +30.5009 (1 row), ETH +19.9399 (2 rows).
- Scorecard fills 73 = reconciler's 73 Binance rows (75 window rows = 73 Binance + 2 OANDA) — no count discrepancy.
- UNVERIFIED closes: **74 of 75** window closes carry no venue verification (scorecard: booked 75, verified 1, UNVERIFIED 74); 73/84 ledger rows carry no order_id (G-trace). Leg (a) code change (kill the fallback-exit booking path) is owed as follow-on work, not in this PR.

## Direction legs status

- (a) Reconciliation to venue truth: DONE this run (evidence filed). Kill-fallback-exit code change: owed, follow-on.
- (b) Telegram per-venue live balances: NOT DONE — code change to `notifications/ledger_pnl.py` owed as follow-on (it formats the ledger file only; verified first-hand via the live scorecard's per-venue block).
- (c) MemoryMax raise: HELD — before-state measured first-hand (Stratex.service 179.7M/180M, peak 188.9M, swap 351M, host 1163M available); FRD-064 Proposal A not locatable as a filed spec and the in-repo precedent (TASK-FUT-015) requires coordinator review before any live change; no review names Stratex.service. Raise + before/after owed once the coordinator names the value.
- (d) Per-entrant verified forward table: FILED in evidence §8 (12 entrants with trades; winners ichimoku_trend +59.99, bar_patterns +41.34, ichimoku_trend_raw +20.64; losers ha_trend_one_candle −80.36, donchian −44.91, bollinger_4h −42.16). Every row is UNVERIFIED except the sleeve's 1 verified close — no strategy cut can be decided from it.

## Next

Work PR with this checkpoint + evidence (2 new files, no board hunk). Paired verification + merge owed. Follow-on legs: (a-code) kill fallback-exit booking, (b) Telegram live balances, (c) MemoryMax raise on coordinator naming.

Five states: implemented YES (reconciliation + evidence) / tested YES (37/37) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; live legs (b)/(c) held as stated).
