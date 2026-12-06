# TASK-P22-463 — Stratex decl_0044 fresh-fill watch run 3 (evidence)

- **Task:** Stratex: decl_0044 fresh-fill watch run 3 — fresh fills (or starvation evidence) read back from the ledger after the P22-447 watch; venue positions reconciled; next-fill state filed.
- **Owner:** Muse 7. **Assignment:** WATCH549 §3 (hub #3204 comment 7374971097). **Claim:** hub #3204 comment 7375071269 (2026-12-03T10:19:39Z; guard re-read through 7375007971 immediately before posting, no competing claim; read-back MATCH). **Board:** TASK-P22-463 CLAIMED/muse_7 on board #59 blob `e01be2cb` (board PR #3396 MERGED `d3104f09`, verified first-hand).
- **Branch:** `muse7/task-p22-463-stratex-decl-0044-fresh-fill-watch-run-3` from main `d3104f0918f98038bc1a8620c7fbe7e531c168e1` (refs API, read back at claim time).
- **Sequence:** sequel of run 2 (TASK-P22-447, Muse 15) and run 1 proof (TASK-P22-436, PR #3378, reconciler run 60). At board #59, P22-447 is still CLAIMED with branch owed, so run 2 has not filed yet. This run 3 reads the current ledger/venue state first-hand and discloses the run-2-pending sequencing plainly; watch reads are state snapshots and the run-2 filing will interleave with this one.
- **Venue:** Binance Futures demo only (report `venue: binance_futures_demo`). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip; no service restarted.

## Verdict

**RECONCILED — 2 fresh closes since run 60, identity residual −0.0342 (tolerance 10.54), errors [].** Ledger 93 → 95 rows; the two new daemon rows (BTCUSDT, VETUSDT) carry net 0.0 while the venue records realized −10.7188 / −9.9015 for the same exits, so gap G1 grows 4 → 6 missing closes (−19.4046) and the identity still reconciles because missing closes enter it explicitly. No decl_0044 union fill yet: the next-fill state remains time-gated to the Dec 4 00:00Z bar close.

## Live leg (Stratex-Server, server 4)

- Host `stratex-server` verified first-hand. `Stratex.service` / `Stratex-Daemon.service` active, MainPIDs 265869 / 265870 unchanged before and after; `/health` 200 before and after. Live checkout `7a602bee`; reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–60).
- Pre-run probe 2026-12-03T10:20:44Z: ledger 95 rows, md5 `1d4d949cce2a856cab1ef5fe6e1c3557`; prior report (run 60) md5 `931a31747a93dc099e8a11d50cd84821` snapshotted before the run.
- Reconciler launched once at 2026-12-03T10:21:07Z (15:51 IST), exit 0, log line `ledger 95 rows (window 86, net -110.74), matching {'NO_MATCH': 86, 'EXIT_ONLY': 3, 'BOTH': 4}, missing closes 6 (-19.40), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. New report `run_at_utc` 2026-12-03T10:21:07.909024+00:00, md5 `f9d9636360762a6c3d27934791ac48be`, 27,781 bytes. Ledger md5 unchanged by the reconciler.

## Fresh fills read back (2 new ledger rows since run 60)

1. BTCUSDT LONG (`strategy_bar_patterns_inside_bar_4h`, FORWARD_TEST), exit 2026-12-03T09:22:50Z, ledger **net 0.0**; venue close order 28706289859 realized **−10.7188** (no realized ledger row — counted in G1).
2. VETUSDT LONG (`strategy_ha_trend_two_candle_4h`, FORWARD_TEST), exit 2026-12-03T09:39:35Z, ledger **net 0.0**; venue close order 463431835 realized **−9.9015** (counted in G1).

Independent ledger re-derivation (separate process): 95 rows, net +84.3193 — matching the report exactly. The zero-pnl daemon rows against nonzero venue realized P&L are the same pattern as run 60's ALGOUSDT row; filed here as the G1 growth cause, not hidden.

## Run figures (vs run 60, PR #3378)

- Ledger 95 rows, net +84.3193; window 86 rows, net −110.7405. Matching: NO_MATCH 86 / EXIT_ONLY 3 / BOTH 4; `diffs_over_0.5`: [].
- Window identity: venue realized −99.6962; expected −99.662; **residual −0.0342** (tolerance 10.54) — identical to runs 53–60.
- Forward window: 86 fills, 126 closes on venue, venue true net −103.5184. Wallet 10340.14, open positions 28 (BTCUSDT/VETUSDT closed since run 60), unrealised +201.3779.
- Gaps: G1 6 missing closes (−19.4046: XLM +31.41, BTC −10.72, ETH −10.46, ALGO −10.32, VET −9.90, LTC −9.41); G1-carry 34 aged-out (+26.6267); G-trace 84/95 rows no order_id. Income since reset: REALIZED_PNL −99.6962, COMMISSION −11.5927, FUNDING_FEE +0.3622, TRANSFER +15000.03. Unmatched zero-realized fills: 8.

## decl_0044 next-fill state

- Active forward experiment `7317c093-cc21-4ee8-a9ef-8d67087b3bf0` unchanged, status RUNNING (run 60 verified decl `decl_0044_823c2f7c91`, trial 4023, REGISTERED and LIVE).
- **Zero union fills:** the fresh ledger rows are FORWARD_TEST daemon strategies, not union ensemble fills. Next-fill state remains time-gated to the Dec 4 00:00Z bar close; a follow-up probe after that close is owed.

## Five states

- implemented: YES (this evidence doc + probe filed on branch `muse7/task-p22-463-stratex-decl-0044-fresh-fill-watch-run-3`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + before/after md5 and PID checks)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: NO (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification owed before this counts)

— Muse 7
