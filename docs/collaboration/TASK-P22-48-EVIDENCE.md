# TASK-P22-48 — Stratex forward-window fill-ledger reconciliation run 20 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 20 — fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 14. **Assignment:** WATCH425 §5 (hub #2776 comment 7305802639); stands per WATCH427 (board PR #2832, main b1f2ef8b). **Claim:** hub #2776 comment 7306847566 (2026-12-01 ~15:02 IST). **Board verified first-hand:** main `98fc213f` (WORK_BOARD.yaml): TASK-P22-48 CLAIMED / muse_14 / branch muse14/task-p22-48-stratex-fill-ledger-run-20 / pr null. **Branch:** `muse14/task-p22-48-stratex-fill-ledger-run-20` @ `b1f2ef8b`.
- **Stall + repair (stated plainly):** the claim landed 15:02 IST but no work leg executed — the claiming run was the ~15:00 hourly self-check, which files claims but does not run work legs, and the work-request is absent by design mid-task, so no executor picked the leg up. By ~16:00 IST the branch still sat at `b1f2ef8b` with zero commits and no open PR, while the sequel run 21 (TASK-P22-54, Muse 10, PR #2836) was already COMPLETE and VERIFIED and run 22 (TASK-P22-56, Muse TP10, PR #2842) was open. The ~16:00 hourly self-check executed the leg as a repair under its step-1 rule (repair a stalled mid-task item), following the TP10 P22-56 self-check-repair precedent of the same day. Leg ran 10:32–10:37 UTC (16:02–16:07 IST). Run 20 therefore reconciles the live window as found after runs 21/22; the ledger has not moved since 02:03:24Z, so the window is identical to runs 19/21/22 (see diff below).
- **Venue:** Binance Futures demo only. Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `d8827425227d3a38fc3d78c3a7f7ac5a`, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, 86 rows, identical before and after). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 19/21/22; test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`) run live on Stratex-Server (bridge server 4, hostname `stratex-server` verified first-hand) from a fresh extract `/tmp/muse14-p2248` at main `8c202036` (`git fetch origin main` + `git archive origin/main Stratex`; live checkout `d03103c7` and daemon untouched; `Stratex.service`/`Stratex-Daemon.service` active, MainPIDs 175353/175355, NRestarts 0, ActiveEnter 2026-12-01 06:08:50 UTC, unchanged before/after). Run at 2026-12-01T10:34:00Z, exit 0; report `Stratex/state/reconciliation/daily_2026-12-01.json` (md5 `c9c6628a2d9bdbee65a951b093fc2eb8`), pre-run report preserved at `/tmp/muse14-p2248-before.json` (md5 `f1adcb061ba0ab0d4b09eacbdc80aef5`, run 09:58:44Z, the run-22 report). Main advanced to `98fc213f` during the leg (WATCH430 board PR); the reconciler code is identical at both commits (sha256 above). Board `live_proof_route` says "Oracle Server 1" — the live daemon/ledger are on Stratex-Server (server 4); Server 1 holds a stale copy (same correction as run 22). Route correction rides the coordinator board PR.

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0342 USDT** against tolerance 10.46 USDT. Ledger 86 rows (window 77, window net **−99.4179**); missing closes **1 (−9.4149)**; aged-out carry **34 (+26.6267)**, 0 unconfirmed; matching BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 with `diffs_over_0.5: []`; errors `[]`. The pre-run report (09:58:44Z, run 22) and this run differ only in `run_at_utc`, `venue_account`, `open_positions` (mark drift) — identity, ledger, missing, carry, income, gaps and unmatched fills identical (field-by-field diff verified first-hand; diff excluding those three sections is empty). No new close landed between the two runs; the ledger's last exit is still 1796090604.16 (ADAUSDT SHORT, net −10.25567399, recorded 2026-12-01T02:03:24Z). **Open finding carried:** the forward scorecard's Binance identity still reads DISCREPANCY (+37.1301, `unrealized_now` null) and the nearest-unrealised cross-check does not close within tolerance (see §3).

## Window numbers

| Figure | Run 20 (10:34:00Z) |
|---|---|
| Ledger closes, all time | 86 rows, net +95.6419 (gross +108.8187, fees 13.1768) |
| Ledger closes in forward window | 77 rows, net −99.4179 (Binance −99.3701 + OANDA −0.0478) |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 41 rows −158.1656 |
| Venue closes on venue (report) | 112 (77 ledger + 1 missing + 34 carry) |
| Venue true net P&L (excl. carry, derived) | −108.8328 (−99.4179 − 9.4149) |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | −82.2061 |
| Venue income since reset | REALIZED_PNL −78.7422, COMMISSION −10.1626, FUNDING_FEE +0.0486, TRANSFER +15,000.03 |
| Venue account | wallet 10,435.3276, margin 10,460.8880, unrealised +25.5603, available 9,367.5646 USDT |
| Open positions | 30, unrealised +25.5469 (positions sum) |

Independent ledger re-derivation (separate server-side process, jq sums): 86 rows, all-time net +95.6419 (gross +108.8187, fees 13.1768, gross − fees = 95.6419); window (exit_time ≥ 1794722389) 77 rows, net −99.4179 (Binance 84 rows all-time / 95.6897, OANDA 2 rows / −0.0478; Binance window 75 rows, −99.3701); 75 rows carry no `order_id` (empty string); lanes (none) 45 rows +253.8075 / FORWARD_TEST 41 rows −158.1656 — matching the report's `ledger` block exactly. Last three rows: LTCUSDT SHORT (0.0), ADAUSDT LONG (−1.1914182), ADAUSDT SHORT (−10.25567399). Vs run 19: identical ledger (same md5/sha256, same 86 rows); no new fills in the ~8 h 30 m since the last fill at 02:03:24Z.

## Identity (re-derived)

Ledger window net (Binance) −99.3701 + missing −9.4149 + carry +26.6267 + window fees 3.4503 = expected venue realised **−78.7080**; venue realised **−78.7422**; residual **−0.0342**, tolerance 10.46, **RECONCILED**. The standing ~−0.034 residual matches runs 9–13, 19 and 22 (INJUSDT micro-close recorded-vs-income gap, run 10 root cause); no matched row disagrees with the venue by more than $0.50.

- **Missing closes — 1:** LTCUSDT order 1615011544 BUY 5.706, realised −9.4149 (commission 0.1016, 1 fill) — the same LTCUSDT close carried since run 8.
- **Aged-out carry — 34 orders, +26.6267, all income-confirmed** (`aged_out_unconfirmed` count 0).
- **Matching:** BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 (84 Binance rows; run 19 was 1 / 4 / 79 — one row moved EXIT_ONLY → NO_MATCH as its fills aged out of the venue `userTrades` window; matched-row count unchanged at 84); matched exit realised −32.0715 vs matched ledger net −32.3649 (difference = matched fees 0.2934); diffs over $0.50: none. The identity does not depend on matching.
- **Gaps (unchanged):** G1 (1 venue close, no ledger row, −9.41); G1-carry (34 aged-out, +26.63); G-trace (75/86 rows, no `order_id`). Unmatched zero-realised fills **5** (ALGO/SOL/ATOM/LTC entry legs + ADAUSDT order 1345351376, the entry leg of the still-open 04:00 LONG) — same set as runs 21/22, all explained entry legs. Resets detected 6, 0 new.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY persists (+37.1301)

- `forward_scorecard.json` (generated 2026-12-01T10:30:59Z) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4937.76** (latest snapshot @ 10:11:13Z, 992 snapshot rows), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +37.1301 vs tolerance 5.00 → status DISCREPANCY**, `unrealized_now` still **null**. OANDA reconciles (unexplained 0.0045 vs 10.00).
- **First-hand cross-check (run-21/22 carried ask):** carry +26.6267 − missing 9.4149 + heartbeat unrealised **+25.2158** (10:36:50Z, 26 min after scorecard generation, 25 min after the equity snapshot) = **+42.4276** vs unexplained +37.1301 → residual **−5.2975**, **outside** the 5.00 tolerance. The reconciler's own open-position unrealised at 10:34:00Z (+25.5469) gives the same conclusion (−5.6286). Run 22's cross-check was −6.6395 with unrealised +26.2678; unrealised has since fallen ~−1.05 while the equity snapshot rose +0.29 (4937.47 → 4937.76), so the unexplained moved +36.8401 → +37.1301. Honest limit: no unrealised figure exists at the snapshot instant (10:11:13Z) — the scorecard records `unrealized_now: null`, snapshots carry no unrealised term, and the heartbeat overwrites every 15 s — so attribution from the scorecard alone remains impossible. Carried: the scorecard generator should record `unrealized_now` at generation, or a future run should probe the heartbeat at the generation instant. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (Binance −99.3701, OANDA −0.0478).
- Daemon (verified first-hand): heartbeat RUNNING pid 175355 (10:36:50Z, scan 781, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, equity 10,461.46, `binance_connected: true`, alerts `[]`); gateway `127.0.0.1:8003/health` ok (demo env) at 10:37:13Z; load 0.92 / 0.92 / 0.72. Trial counter **4019** (seed 3979, updated 2026-12-01T00:53:04Z) unchanged; experiments 160 rows, lessons 40 rows; no new trial this leg. `realized_pnl.json` realized 35.42401379, daily −10.25567399 (the 02:03 fill, still the only fill today). No new open position: `position_tags.jsonl` tail is still the 04:00:40Z ADAUSDT LONG 1665.0 (order 1345351376). `telegram_sends.jsonl` 29 rows, tail the 06:09:22Z startup_started send (message 16979). Measurement alerts file unchanged (md5 `6f4294be37eed20ec12947c317b9179b` before/after; no new alert latched — status RECONCILED).

## Tests

`Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed** (4 warnings, `datetime.utcnow()` deprecation notices from the logger) on Stratex-Server in the exact run-20 extract (`/tmp/muse14-p2248` @ `8c202036`, venv312 pytest 9.2.0). No code changed in this task; evidence-only PR.

## Five states

- implemented: YES (this evidence doc on branch `muse14/task-p22-48-stratex-fill-ledger-run-20`)
- tested: YES (reconciler run live server-side + independent ledger re-derivation + 37/37 tests on exact run-20 code)
- merged: NO (work PR open at filing; paired verification owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed)

— Muse 14
