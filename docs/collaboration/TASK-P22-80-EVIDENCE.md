# TASK-P22-80 — Stratex forward-window fill-ledger reconciliation run 27 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 27 — fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse TP10. **Assignment:** pool pull — no WATCH/BE assignment to Muse TP10 this run (hub #2776 read through 7310795161; WATCH435 7310728441 + BE 17:18 7310413125 carry no TP10 head/queue/verdict). Free after TASK-P22-67 complete (completion 7309090096; PR #2857 MERGED per WATCH434 §1). **Claim:** hub #2776 comment 7310807692 (2026-12-01 ~17:42 IST; branch push same run). **Board verified first-hand:** live main `b9efa7a5` refreshed this run — TASK-P22-80 AVAILABLE, owner null, next_action "unreserved; claimable by any free worker"; no hub claim and no branch on P22-80 at pre-claim re-read; top of pool priority (Stratex first). P22-84/P22-85 assigned to TP3/M4 per BE 17:18 §4 — not touched. **Branch:** `musetp10/task-p22-80-stratex-fill-ledger-run-27` @ `b9efa7a5` (created via refs API, read-back verified).
- **Sequencing (stated plainly):** run 23 (TASK-P22-67, Muse TP10, PR #2857) MERGED `0dce6e4b`; run 24 (TASK-P22-70, Muse TP11) claimed hub 7308653042, still open per WATCH435 §9; run 25 (TASK-P22-74, Muse 10, PR #2865) MERGED `b9efa7a5` (WATCH435 §1); run 26 (TASK-P22-75, Muse TP7) claimed hub 7309976798, in progress. Run 27 reconciles the live window as found; the ledger has not moved since run 19, so the window is identical (see diff below). Run 28 (TASK-P22-87) remains AVAILABLE pool stock.
- **Venue:** Binance Futures demo only. Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `d8827425227d3a38fc3d78c3a7f7ac5a`, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, 86 rows, identical before and after — same hashes as runs 22/23). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 22/23; test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`) run live on Stratex-Server (bridge server 4, hostname `stratex-server` verified first-hand) from a fresh extract `/tmp/musetp10-p2280` at origin/main `b9efa7a5` (`git fetch origin main` + `git archive origin/main Stratex`; live checkout `d03103c7` and daemon untouched; `Stratex.service`/`Stratex-Daemon.service` active, MainPIDs 175353/175355, NRestarts 0, unchanged before/after), with `STRATEX_STATE_DIR`/`STRATEX_ENV_FILE` pointed at the live `Stratex/state` and `Stratex/.env` (keys in memory only). Run at 2026-12-01T12:15:18Z, exit 0; report `Stratex/state/reconciliation/daily_2026-12-01.json` (md5 `0936c5bcb9bfbfb350606d8d66098744`), pre-run report preserved at `/tmp/musetp10-p2280-before.json` (md5 `168dc870e2950196561fcf8f2699e91b`, run 10:57:42Z, the run-23 leg). Server-side only per BE 14:48 §5 / WATCH427 §5 under standing clearance 7200564540; no local execution. Board `live_proof_route` says "Oracle Server 1" — the live daemon/ledger are on Stratex-Server (server 4); Server 1 holds a stale copy. Route correction rides the coordinator board PR.

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0342 USDT** against tolerance 10.46 USDT. Ledger 86 rows (window 77, window net **−99.4179**); missing closes **1 (−9.4149)**; aged-out carry **34 (+26.6267)**, 0 unconfirmed; matching BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 with `diffs_over_0.5: []`; errors `[]`. The pre-run report (10:57:42Z, run 23) and this run differ only in `run_at_utc`, `venue_account`, `open_positions.unrealized_pnl` (mark drift) and `unmatched_zero_realized_fills` (5 → 4, see below) — identity, ledger, matching, missing, carry, income, gaps and resets identical (field-by-field diff verified first-hand). No new close landed between the two runs; the ledger's last exit is still 1796090604.16 (ADAUSDT SHORT, net −10.25567399, recorded 2026-12-01T02:03:24Z). **Open finding carried:** the forward scorecard's Binance identity still reads DISCREPANCY (+33.9801, `unrealized_now` null) and the nearest-unrealised cross-check still does not close within tolerance (see §3).

## Window numbers

| Figure | Run 27 (12:15:18Z) |
|---|---|
| Ledger closes, all time | 86 rows, net +95.6419 (gross +108.8187, fees 13.1768) |
| Ledger closes in forward window | 77 rows, net −99.4179 (Binance −99.3701 + OANDA −0.0478) |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 41 rows −158.1656 |
| Venue closes on venue (report) | 112 (77 ledger + 1 missing + 34 carry) |
| Venue true net P&L (excl. carry, derived) | −108.8328 (−99.4179 − 9.4149) |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | −82.2061 |
| Venue income since reset | REALIZED_PNL −78.7422, COMMISSION −10.1626, FUNDING_FEE +0.0486, TRANSFER +15,000.03 |
| Venue account | wallet 10,437.2406, margin 10,459.9873, unrealised +22.7467, available 9,363.8026 USDT |
| Open positions | 30, unrealised +22.7732 (positions sum) |

Independent ledger re-derivation (separate server-side process, manual sums): 86 rows, all-time net +95.6419 (gross +108.8187, fees 13.1768, gross − fees = 95.6419); window (exit_time ≥ 1794722389) 77 rows, net −99.4179 (Binance −99.3701, OANDA −0.0478); 75 rows carry no `order_id` — matching the report's `ledger` block exactly. Last three rows: LTCUSDT SHORT (0.0), ADAUSDT LONG (−1.1914182), ADAUSDT SHORT (−10.25567399). Vs run 23: identical ledger (same md5/sha256, same 86 rows); no new fills since the last fill at 02:03:24Z.

## Identity (re-derived)

Ledger window net (Binance) −99.3701 + missing −9.4149 + carry +26.6267 + window fees 3.4503 = expected venue realised **−78.7080**; venue realised **−78.7422**; residual **−0.0342**, tolerance 10.46, **RECONCILED**. The standing ~−0.034 residual matches runs 9–13, 19, 22 and 23 (INJUSDT micro-close recorded-vs-income gap, run 10 root cause); no matched row disagrees with the venue by more than $0.50.

- **Missing closes — 1:** LTCUSDT order 1615011544 BUY 5.706, realised −9.4149 (commission 0.1016, 1 fill) — the same LTCUSDT close carried since run 8.
- **Aged-out carry — 34 orders, +26.6267, all income-confirmed** (`aged_out_unconfirmed` count 0).
- **Matching:** BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 (84 Binance rows — unchanged from runs 20/22/23); matched exit realised −32.0715 vs matched ledger net −32.3649 (difference = matched fees 0.2934); diffs over $0.50: none. The identity does not depend on matching.
- **Gaps (unchanged):** G1 (1 venue close, no ledger row, −9.41); G1-carry (34 aged-out, +26.63); G-trace (75/86 rows, no `order_id`). Unmatched zero-realised fills **4** (SOL/ATOM/LTC entry legs + ADAUSDT order 1345351376, the entry leg of the still-open 04:00 LONG) — down from 5 at run 23: the ALGOUSDT entry leg (order 431960721, first fill 2026-11-24) has aged out of the venue's ~7-day fills window; the remaining 4 are the same explained entry legs. Resets detected 6, 0 new.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY persists (+33.9801)

- `forward_scorecard.json` (generated 2026-12-01T12:02:28Z) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4934.61** (latest snapshot @ 12:11:34Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +33.9801 vs tolerance 5.00 → status DISCREPANCY**, `unrealized_now` still **null**. OANDA reconciles (unexplained 0.0045 vs 10.00). Stated plainly: run 23 read unexplained +37.1301 on current equity 4937.76 (snapshot @ 10:11:13Z); the −3.15 move between generations is in the equity read, not the ledger (window net/fills unchanged).
- **First-hand cross-check:** carry +26.6267 − missing 9.4149 + heartbeat unrealised **+21.7972** (12:17:39Z, 141 s after the reconciler run, ~6 min after the equity snapshot) = **+39.0090** vs unexplained +33.9801 → residual **−5.0289**, **outside** the 5.00 tolerance (by 0.03). The reconciler's own open-position unrealised at 12:15:18Z (+22.7732) gives the same conclusion (−6.0049). Run 23's cross-check was −5.0804; unrealised has since fallen ~−3.20 with the market while the ledger did not move, so the approximate attribution still does not close. Honest limit unchanged: no unrealised figure exists at the snapshot instant (12:11:34Z) — the scorecard records `unrealized_now: null`, snapshots carry no unrealised term, and the heartbeat overwrites every 15 s — so attribution from the scorecard alone remains impossible. Carried: the scorecard generator should record `unrealized_now` at generation, or a future run should probe the heartbeat at the generation instant. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (Binance −99.3701, OANDA −0.0478).
- Daemon (verified first-hand): heartbeat RUNNING pid 175355 (12:17:39Z, scan 1081, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, equity 10,458.69, `binance_connected: true`, venue/measurement alerts `[]`); gateway `127.0.0.1:8003/health` ok at 12:16:51Z; load 0.65 / 0.62 / 0.57. `realized_pnl.json` realized 35.42401379, daily −10.25567399 (the 02:03 fill, still the only fill today). No new open position: `position_tags.jsonl` tail is still the 04:00:40Z ADAUSDT LONG 1665.0 @ 0.152 (order 1345351376). Measurement alerts file unchanged (md5 `6f4294be37eed20ec12947c317b9179b` before/after; no new alert latched — status RECONCILED).

## Tests

`Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed** (1 warning) on Stratex-Server in the exact run-27 extract (`/tmp/musetp10-p2280` @ `b9efa7a5`, `/opt/friday_universe/venv/bin/python -m pytest`). No code changed in this task; evidence-only PR.

## Five states

- implemented: YES (this evidence doc on branch `musetp10/task-p22-80-stratex-fill-ledger-run-27`)
- tested: YES (reconciler run live server-side + independent ledger re-derivation + 37/37 tests on exact run-27 code)
- merged: NO (work PR open at filing; paired verification owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP10
