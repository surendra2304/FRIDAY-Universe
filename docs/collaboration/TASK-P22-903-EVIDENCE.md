# TASK-P22-903 — Stratex zero-gross booking + BTC matcher fix — EVIDENCE

- Task: TASK-P22-903 (Stratex: zero-gross booking + BTC matcher fix), P1. Claim: hub #4051 comment 7481293352 (2026-12-07T11:58:34Z / 17:28:34 IST). Queue: 903 HEAD.
- Branch: `musetp10/task-p22-903-zero-gross-btc-matcher` @ live main `2556467e4`. Code commit: `8740da99` (this PR adds the evidence doc on top).
- Method: live ledger + venue reads on Stratex-Server (server 4) via the Friday Bridge, first-hand this run; three code fixes; local tests; corrected re-run of the STR-044 reconciler from the fixed branch on server 4. No order placed, no ledger write, no live report overwritten. Server 4 checkout HEAD `7a602bee` (differs from local main `2556467e4`); daemon `Stratex-Daemon` active, MainPID 276918.
- Acceptance: "Fix the zero-gross booking path behind run 20 residual -60.67 (7 zero-gross bookings, missing closes 3 to 11, BTC matcher miss); re-run the reconciler on Stratex-Server and file corrected ledger evidence." Live count differs from the brief by one: **8** zero-gross bookings in the Dec 3–5 batch (plus LTC Nov 27) — see §1.

## 1. Diagnosis (live data, Stratex-Server)

- Ledger `Stratex/state/fill_ledger.jsonl`: 123 rows; forward window 114 rows, net **−12.7093**. Daemon report `Stratex/state/reconciliation/daily_2026-12-07.json` (run 11:39:10 UTC): venue realized **202.3017** vs expected 262.9689 → residual **−60.6672**, tolerance 10.67, **DISCREPANCY**. Missing closes **11, +252.9192 USDT**. Matching: NO_MATCH 91, EXIT_ONLY 8, BOTH 21, ENTRY_ONLY 1. Unmatched zero-realized fills 20. Aged-out carry 35, +17.2118.
- The 11 missing closes: ALGOUSDT 435073458 SELL 2021.3 **+39.5674**; VETUSDT 463549828 BUY 55621.0 **−10.1786**; TRXUSDT 1178351670 BUY 750.0 **+19.7335** (2 fills); ATOMUSDT 651054167 BUY 151.7 **+20.6312**; INJUSDT 337614274 BUY 19.0 **+20.254**; **BTCUSDT 28709472313 BUY 0.0106 +60.6331**; MANAUSDT 247765114 BUY 1342.0 **+20.6393**; XRPUSDT 3556694063 BUY 93.7 **+21.1762**; ETCUSDT 687420040 BUY 14.63 **+20.9355**; DOTUSDT 670170879 BUY 102.7 **+18.866**; BCHUSDT 2620973139 BUY 0.388 **+20.6616**.
- Zero-gross ledger rows: 40 total; 30 are Nov-19 reset-wiped rows (by-design NO_MATCH). **8 FORWARD_TEST rows Dec 3–5** (TRX 750.0, ATOM 151.7, INJ 19.0, MANA 1342.0, XRP 93.7, ETC 14.63, DOT 102.7, BCH 0.388) plus LTCUSDT SHORT 5.706 (Nov 27). All SL_TP_BROKER, `fees_source: "broker"`, gross/net/fees all 0.0, exit_price = stale mark price. The 8 map exactly onto 8 of the 11 missing closes; the other 3 are ALGO + VET (genuine gaps) + BTC (matcher miss). Missing closes were 3 before the Dec 3–5 bookings, now 11.
- For each of the 8, the venue exit fills EXIST within seconds of the recorded exit_time — but the recorded exit_price is off by 1.3–21.5% (TRX ~1.3%, ATOM 3.8%, INJ 4.6%, MANA 12.5%, XRP 20.6%, ETC 18.7%, DOT 19.7%, BCH 21.5%), so the matcher fails on PRICE, not time. True values of the 8 closes: TRX **+19.7335** (VWAP ~0.2836); ATOM **+20.6312** @1.050; INJ **+20.254** @5.591; MANA **+20.6393** @0.04522; XRP **+21.1762** @0.6990; ETC **+20.9355** @4.228; DOT **+18.866** @0.4891; BCH **+20.6616** @155.13 (sum ≈ **+162.89**).
- BTC row (live): SHORT qty 0.0053, entry 53077.1, exit 47357.0, gross **+60.63306**, net +60.43226632, fees 0.20079368, recorded 2026-12-04T22:45:55.573990Z. Venue close: BUY 0.0106 @ 47357, realized +60.63306, order 28709472313, fill 565029095, 16.5s before the ledger exit_time. Gross = (53077.1−47357.0)×0.0106 exactly; the row's qty is half the true qty. Cause — **double-open**: two position tags 9s apart (ts 1796294615.40 order 28706431223; ts 1796294624.17 order 28706431325), both BTCUSDT SHORT 0.0053 @ 53077.1, strategy_donchian_turtle_n20_b26_4h; the daemon tracks one position per (venue, symbol), so the second open overwrote the first while the broker held 0.0106. Removing BTC from the missing closes gives residual **−0.0341** (within tolerance → RECONCILED): the entire −60.67 residual is this double-count.

## 2. Root causes (code verified first-hand)

1. Adapter `Stratex/exchanges/binance_futures_adapter.py` `get_realized_pnl` (~line 497) called `get_user_trades(symbol, start_ms=since_ms)` — a startTime-bounded userTrades read silently misses fills on demo-fapi (LEDGER-001 proved 28 missed; the STR-044 reconciler deliberately uses no startTime). It returns a zeros dict `{gross 0, fees 0, net 0, trades 0, last_price 0, last_time 0}` when no fills are found.
2. Daemon `Stratex/autonomy/run_daemon.py` `_reconcile_positions` (~line 1311) trusted ANY non-empty pnl_info (`if pnl_info:`) — booked the zeros as broker truth with `fees_source: "broker"` and exit_price falling back to `pos.mark_price`. `multi_venue_engine.py`'s close path (ENGINE_CLOSE) already guards on `trades > 0` — the pattern to mirror.
3. Matcher `Stratex/scripts/daily_fill_ledger_reconciliation.py` `match_ledger_rows`: the per-fill and order fallbacks require qty within 1% — BTC 0.0053 vs 0.0106 fails by 100%.

## 3. Fixes (commit 8740da99)

1. **Adapter** (`Stratex/exchanges/binance_futures_adapter.py`): `get_realized_pnl` now calls `get_user_trades(symbol, limit=1000)` with **no startTime** and applies the `since_ms` floor client-side. Docstring cites TASK-P22-903 + LEDGER-001.
2. **Daemon** (`Stratex/autonomy/run_daemon.py`): `broker_figures = bool(pnl_info and int(pnl_info.get("trades", 0) or 0) > 0)`; broker figures are trusted only then, otherwise the ticker-estimate fallback runs; `fees_source` is now `"broker" if broker_figures else "estimate"` (previously `"broker" if pnl_info` — which would have mislabelled estimates as broker).
3. **Matcher** (`Stratex/scripts/daily_fill_ledger_reconciliation.py`): new `_find_realized_anchor()` — an exit-side fallback matching on symbol + side + VWAP 0.5% + time 5 min + realized P&L within `CARRY_INCOME_TOL_USD` (**0.05**), never qty; called after the order fallback when the exit is still unmatched; sets `exit_mode: "realized"` and consumes the group. The tolerance was tightened from `max(0.5, 1%)` after `test_match_rejects_wrong_qty_price_time` failed under it; 0.05 is the file's established "same close, different read" tolerance. Zero-gross rows can never anchor (|0 − realized| ≤ 0.05 fails for any real close).

## 4. Tests — 47 passed

- `Stratex/tests/test_daily_fill_ledger_reconciliation.py` + `Stratex/tests/test_binance_futures_realized_pnl.py` + `Stratex/tests/test_fwd007_booking_integrity.py`: **47 passed** (reconciler 39, daemon 6, adapter 2), 227 warnings (pre-existing), in a local venv (`~/tp10-venv`, pytest 9.2.0; installed only pytest/requests/httpx/pandas/numpy/python-dotenv — a full `requirements-ci.txt` install failed on the 512 MB /tmp tmpfs, Errno 28, so the venv was rebuilt on the home disk).
- New tests: `test_match_realized_anchor_btc_double_open` (BOTH, `exit_match_mode == "realized"`, exit_order_id 28709472313, exit_realized_pnl ≈ 60.63306, missing == [] with FILLED orders) and `test_match_zero_gross_row_never_anchors` (XRP case: ENTRY_ONLY, exit_match_mode None, missing has 1 order 3556694063 realized ≈ 21.1762); `test_reconciler_never_books_zero_gross_on_empty_venue_read` (zeros-dict pnl; SHORT USDJPY qty 15, entry 159.691, mark 160.0 → gross/net ≈ −4.635, fees 0, `fees_source == "estimate"`, realized_pnl ≈ 95.365); `test_get_realized_pnl_reads_without_start_time` (stubbed `get_user_trades`; asserts `start_ms is None`, limit 1000, only fills ≥ since_ms summed: trades 2, gross 5.0, fees 0.3, net 4.7, last_price 102.0, last_time 3000) and `test_get_realized_pnl_empty_read_returns_zeros`. `py_compile` clean on all 6 changed/new files.

## 5. Corrected re-run on Stratex-Server (fixed script, this run)

- Command (server 4, exit 0): `git fetch origin musetp10/task-p22-903-zero-gross-btc-matcher` + `git archive 8740da99 Stratex` to `/tmp/903-run`, then `/opt/friday_universe/venv/bin/python /tmp/903-run/Stratex/scripts/daily_fill_ledger_reconciliation.py --state-dir /opt/friday_universe/Stratex/state --env-file /opt/friday_universe/Stratex/.env --out-dir /tmp/903-recon --date 2026-12-07`. The 15 prior daily reports (Nov 23–Dec 7) were copied into `/tmp/903-recon` first so the STR-104 aged-out carry loads from priors (a fresh out-dir alone would give residual +17.18 because carry = 0).
- Live daemon report (11:39:10 UTC) vs corrected re-run (12:17:47 UTC):

| | Live (daemon) | Corrected (fixed script) |
|---|---|---|
| Status | DISCREPANCY | **RECONCILED** |
| Residual | −60.6672 | **−0.0341** (tolerance 10.68) |
| Missing closes | 11 (+252.9192) | **10 (+192.2861)** |
| Matching | NO_MATCH 91, EXIT_ONLY 8, BOTH 21, ENTRY_ONLY 1 | NO_MATCH 91, EXIT_ONLY 8, **BOTH 22, ENTRY_ONLY 0** |
| Rows matched | 121 | 121 |
| Matched exit realized / ledger net | 17.9844 / 16.0207 | 78.6175 / 76.4529 |
| Diffs over 0.5 USDT | none | none |
| Aged-out carry | 35 (+17.2118) | 35 (+17.2118, unchanged) |

- Window identity (corrected): venue realized 202.3017, ledger window net −12.6615 (binance-only; all-venue forward net −12.7093, oanda −0.0478 excluded), missing closes realized 192.2861, aged-out carry 17.2118, ledger window fees 5.4994, expected venue realized 202.3358, residual −0.0341.
- BTC order 28709472313 is absent from the missing closes; the only class change is ENTRY_ONLY → BOTH — the anchor firing, the only path that moves a row to BOTH without a qty match.
- The live `daily_2026-12-07.json` was **not** overwritten — it still reads DISCREPANCY (run 11:39:10 UTC, residual −60.6672). The corrected report lives in `/tmp/903-recon` on server 4; its numbers are recorded here in full.
- Missing closes remaining (10): ALGO 435073458 +39.5674; VET 463549828 −10.1786; TRX 1178351670 +19.7335; ATOM 651054167 +20.6312; INJ 337614274 +20.254; MANA 247765114 +20.6393; XRP 3556694063 +21.1762; ETC 687420040 +20.9355; DOT 670170879 +18.866; BCH 2620973139 +20.6616.

## 6. Decisions and follow-ups

- **No correction rows appended for the 8 historical zero-gross rows.** Appending `VENUE_CLOSE_CORRECTION` rows mutates live production data; the one precedent (oanda USDJPY trade 470) was owner-ordered. The code is fixed, the matcher is fixed, and the evidence is filed; correction rows are a follow-up for coordinator/owner decision. True values for the 8 are tabulated in §1 (sum ≈ +162.89).
- Follow-up 1: correction-rows decision for the 8 zero-gross rows (§1 values) — coordinator/owner.
- Follow-up 2: daemon double-open position tracking — `place_order` should accumulate qty on re-entry to the same (venue, symbol, side) rather than overwrite the tracked position (the BTC double-open root cause).
- Follow-up 3: ALGO + VET remain genuine missing closes (2 orders, net +29.3888) — still unexplained gaps, not covered by this fix.

## 7. Verdict

- **Fixed and re-proven live: RECONCILED.** The corrected reconciler run on Stratex-Server takes the Dec-7 residual from −60.6672 to −0.0341, inside tolerance; the BTC double-open close now matches via the realized-P&L anchor and the 8 zero-gross rows can never anchor. The booking path can no longer write $0 broker closes, and the adapter can no longer miss fills on a startTime-bounded read.
- Five states: implemented YES / tested YES (47 passed) / merged NO / deployed NO (deploy leg rides CD after merge; daemon restart needed for the booking-path fix) / production-verified NO — paired verification owed.

— Muse TP10, 2026-12-07 ~18:15 IST
