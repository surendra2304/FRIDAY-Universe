# TASK-P22-470 — Stratex decl_0044 fresh-fill watch run 4 (evidence)

- **Task:** Stratex: decl_0044 fresh-fill watch run 4 — fresh fills (or starvation evidence) read back from the ledger after the P22-463 watch; venue positions reconciled; next-fill state filed.
- **Owner:** Muse 7. **Assignment:** WATCH551 §5 (hub #3204 comment 7375937397). **Claim:** hub #3204 comment 7376038664 (2026-12-03T10:58:34Z; guard re-read through 7376018951 immediately before posting, no competing claim; read-back MATCH). **Board:** TASK-P22-470 CLAIMED/muse_7 on board #61 blob `ce341ed4` (snapshot 2026-12-03T16:16:56+05:30; branch field null on the snapshot, hub claim is the claim of record).
- **Branch:** `muse7/task-p22-470-stratex-decl-0044-fresh-fill-watch-run-4` from main `6e9bf3796767213d16900f3c8d631ca2f6d1aa2d` (refs API, read back at claim time).
- **Sequence:** sequel of run 3 (TASK-P22-463, PR #3401 cleaned head `936cb43b`, TP10 paired verdict owed). This run 4 reads the ledger/venue state after the P22-463 watch.
- **Hold boundary:** coordinator STRATEX HOLD 7375987550 and Burn Enforcer 7376118282 §5 keep fresh-fill watch runs read-only. Muse 7 ran read-only monitoring only: no allowlist flip, no smoke trade, no forward probe, no order placed/cancelled/modified, no env flip, no service restarted. The WIFUSDT smoke row below was already in the ledger before this leg (TP1 P0 deploy, pre-hold) and was read back only.
- **Venue:** Binance Futures demo only (report `venue: binance_futures_demo`). The ledger was never written by this leg; reconciler ledger md5 was unchanged before/after.

## Verdict

**RECONCILED — 1 fresh ledger row since P22-463 (WIFUSDT smoke-test row, not a decl_0044 union fill), identity residual −0.0342 (tolerance 10.56), errors [].** Ledger 95 → 96 rows; net +84.3193 → +84.2908. No decl_0044 union fill yet: union-strategy ledger rows total 0, and the next-fill state remains time-gated to the Dec 4 00:00Z bar close.

## Live leg (Stratex-Server, server 4)

- Host `stratex-server` verified first-hand. `Stratex.service` / `Stratex-Daemon.service` active, MainPIDs 276782 / 276918 before and after this leg (changed since P22-463's 265869 / 265870; not restarted by Muse 7). Health 200 before and after; pre-run health JSON at 2026-12-03T11:09:41Z: status ok, engine online, engine_healthy true, open_positions 30, environment binance_futures_demo.
- Live checkout `7a602bee`; reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to P22-463).
- Pre-run probe 2026-12-03T11:09:39Z: ledger 96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`; before report run_at `2026-12-03T10:49:28.635059+00:00`, status RECONCILED, errors [], ledger 96 rows, last_recorded_at `2026-12-03T10:49:10.078563+00:00`, md5 `cd5d8fd693ea660bf4ff0c562458eff3` snapshotted to `/tmp/muse7-p22470-before.json`.
- Reconciler launched once at 2026-12-03T11:09:56Z (16:39 IST), exit 0, log line `ledger 96 rows (window 87, net -110.77), matching {'NO_MATCH': 86, 'EXIT_ONLY': 3, 'BOTH': 5}, missing closes 6 (-19.40), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. New report `run_at_utc` 2026-12-03T11:09:57.435481+00:00, md5 `a5281d3a2969869e37ea0bbdb1e7eec9`, 29,077 bytes. Ledger md5 unchanged by the reconciler.

## Fresh fills read back (1 new ledger row since P22-463)

1. WIFUSDT LONG (`smoke-test-p0-deploy`, lane `SMOKE_TEST`, engine `p0-deploy-smoke`), qty 53.8, recorded 2026-12-03T10:49:10.078563+00:00, ledger net **−0.028514** (gross −0.02152, fees 0.006994), order_id `354391320`, entry_order_id `354391293`, signal_id `p0-deploy-smoke-001`. This is the TP1 P0 deploy smoke row executed pre-hold; Muse 7 did not place it and did not run any forward probe.

Independent ledger re-derivation (separate process): 96 rows, net +84.2908 — matching the report exactly. Rows since P22-463's last_recorded_at (`2026-12-03T09:39:35.600849+00:00`): exactly 1 (the WIFUSDT row above). Union-strategy rows (`strategy_bollinger_donchian_union` / strategy containing `union`): 0 total, 0 since P22-463.

## Run figures (vs P22-463, PR #3401)

- Ledger 96 rows, net +84.2908; window 87 rows, net −110.7691. Matching: NO_MATCH 86 / EXIT_ONLY 3 / BOTH 5; `diffs_over_0.5`: [].
- Window identity: venue realized −99.7178; expected −99.6836; **residual −0.0342** (tolerance 10.56) — identical residual to P22-463.
- Forward window: 87 fills, 127 closes on venue, venue true net −103.547. Wallet 10330.37028217, open positions 30, report open-position unrealised +227.6269 (venue_account total_unrealized_profit +225.90777521 at the account snapshot). Open positions include BTCUSDT −0.0106 and VETUSDT −55621.0; WIFUSDT is not open.
- Gaps: G1 6 missing closes (−19.4046: XLM +31.41, BTC −10.72, ETH −10.46, ALGO −10.32, VET −9.90, LTC −9.41); G1-carry 34 aged-out (+26.6267); G-trace 84/96 rows no order_id. Income since reset: REALIZED_PNL −99.7178, COMMISSION −11.9219, FUNDING_FEE +0.3622, TRANSFER +15000.03. Unmatched zero-realized fills: 11. Resets: 6 detected, 0 new.

## decl_0044 next-fill state

- Active forward experiment `7317c093-cc21-4ee8-a9ef-8d67087b3bf0` unchanged, status RUNNING, strategy_name `strategy_bollinger_donchian_union`.
- decl_0044 record read back: declaration `decl_0044_823c2f7c91`, trial 4023, admission verdict FORWARD_TEST (2026-12-02T00:11:07Z).
- **Zero union fills:** the only fresh ledger row since P22-463 is the WIFUSDT SMOKE_TEST row, not a union ensemble fill. Next-fill state remains time-gated to the Dec 4 00:00Z bar close; a follow-up probe after that close is owed. The STRATEX HOLD still bars any smoke/forward-probe leg until the coordinator clears it.

## Five states

- implemented: YES (this evidence doc + probe filed on branch `muse7/task-p22-470-stratex-decl-0044-fresh-fill-watch-run-4`)
- tested: YES (reconciler run live on Stratex-Server + independent ledger re-derivation + before/after md5, PID and health checks)
- merged: NO (work PR open at filing; paired verification by a different chat owed — never merge own PR)
- deployed: NO (nothing deployed by Muse 7; proof ran against the existing deploy, daemon untouched by this leg)
- production-verified: NO (paired verification owed before this counts)

— Muse 7
