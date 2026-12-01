# TASK-P22-45 — Stratex forward-window fill-ledger reconciliation run 19 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 19 — fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 7. **Assignment:** WATCH423 §5 (hub #2776 comment 7305134080). **Claim:** hub #2776 comment 7305149063. **Board verified first-hand** on main `e4a7ad09` (blob `d72bafc0`): TASK-P22-45 P1, AVAILABLE / owner null. **Branch:** `muse7/task-p22-45-stratex-fill-ledger-run-19` from main `e4a7ad09`.
- **Venue:** Binance Futures demo only. Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `d8827425227d3a38fc3d78c3a7f7ac5a`, 86 rows, identical before and after).
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to STR-111 run 13; test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`) run live on Stratex-Server (server 4, hostname `stratex-server` verified first-hand) from a fresh extract `/tmp/muse7-p2245` at `e4a7ad09` (`git fetch origin main` + `git archive`; live checkout `d03103c7` and daemon untouched; `Stratex.service`/`Stratex-Daemon.service` active, MainPIDs 175353/175355 unchanged). Run at 2026-12-01T08:19:27Z; report `Stratex/state/reconciliation/daily_2026-12-01.json` (md5 `d68ad7983ff853af8a79ff3e38b87391`), pre-run report preserved at `/tmp/muse7-p2245-before.json` (md5 `ab1c4d9e743b83d6f344e0b6b90518e6`, run 08:15:04Z).

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0342 USDT** against tolerance 10.46 USDT. Ledger 86 rows (window 77, window net **−99.4179**); missing closes **1 (−9.4149)**; aged-out carry **34 (+26.6267)**, 0 unconfirmed; matching BOTH 1 / EXIT_ONLY 4 / NO_MATCH 79 with `diffs_over_0.5: []`; errors `[]`. The pre-run report (08:15:04Z, run-18 window) and this run differ only in `run_at_utc`, `venue_account` and `open_positions` (mark drift) — identity, ledger, missing, carry and income identical. No new close landed between the two runs; the ledger's last exit is 1796090604.16 (ADAUSDT SHORT, gross −10.14).

## Window numbers

| Figure | Run 19 (08:19:27Z) |
|---|---|
| Ledger closes, all time | 86 rows, net +95.6419 (gross +108.8187, fees 13.1768) |
| Ledger closes in forward window | 77 rows, net −99.4179 (Binance −99.3701 + OANDA −0.0478) |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 41 rows −158.1656 |
| Venue closes on venue (report) | 112 (77 ledger + 1 missing + 34 carry) |
| Venue true net P&L (excl. carry, derived) | −108.8328 (−99.4179 − 9.4149) |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | −82.2061 |
| Venue income since reset | REALIZED_PNL −78.7422, COMMISSION −10.1626, FUNDING_FEE +0.0486, TRANSFER +15,000.03 |
| Venue account | wallet 10,430.3477, margin 10,458.8145, unrealised +28.4668, available 9,371.5012 USDT |
| Open positions | 30, unrealised +28.4916 (positions sum) |

Independent ledger re-derivation (separate process, manual sums): 86 rows, all-time net +95.6419 — matching the report's `ledger` block exactly. Last three rows: LTCUSDT SHORT (0.0), ADAUSDT LONG (−1.1739), ADAUSDT SHORT (−10.14). Vs STR-111 run 13 (84 rows): +2 ADAUSDT closes; window net moved −87.9709 → −99.4179 accordingly.

## Identity (re-derived)

Ledger window net (Binance) −99.3701 + missing −9.4149 + carry +26.6267 + window fees 3.4503 = expected venue realised **−78.7080**; venue realised **−78.7422**; residual **−0.0342**, tolerance 10.46, **RECONCILED**. The standing ~−0.034 residual matches runs 9–13 (INJUSDT micro-close recorded-vs-income gap, run 10 root cause); no matched row disagrees with the venue by more than $0.50.

- **Missing closes — 1:** LTCUSDT order 1615011544 BUY 5.706, realised −9.4149 (commission 0.1016, 1 fill) — the same LTCUSDT close carried since run 8; the other three run-13 missing closes (SUI/VET/SAND) no longer appear as missing (their fills have aged into the carry set: carry 31 → 34, +18.3716 → +26.6267).
- **Aged-out carry — 34 orders, +26.6267, all income-confirmed** (`aged_out_unconfirmed` count 0).
- **Matching:** BOTH 1 / EXIT_ONLY 4 / NO_MATCH 79 (84 Binance rows); matched exit realised −42.7337 vs matched ledger net −43.1088 (difference = matched fees 0.3751); diffs over $0.50: none. Fills continue ageing out of `userTrades`; the identity does not depend on matching.

## Tests

`Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed** (1 warning) on Stratex-Server in the exact run-19 extract. No code changed in this task; evidence-only PR.

## Five states

- implemented: YES (this evidence doc on branch `muse7/task-p22-45-stratex-fill-ledger-run-19`)
- tested: YES (reconciler run live + independent ledger re-derivation + 37/37 tests on exact run-19 code)
- merged: NO (work PR open at filing; paired verification owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed)

— Muse 7
