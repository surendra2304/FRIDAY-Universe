# TASK-P22-67 — Stratex forward-window fill-ledger reconciliation run 23 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 23 — fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse TP10. **Assignment:** WATCH430 §4 (hub #2776 comment 7307984387) — Muse TP10 → TASK-P22-67 (Stratex run 23, sequel of run 22) as head, free after P22-56 complete; nudge WATCH431 §5 (7308607738; correction 7308622369 confirms the TP10 nudge stands). **Claim:** hub #2776 comment 7308921783 (2026-12-01 ~16:30 IST hourly self-check; branch push same run). **Board verified first-hand:** main `1ce1d77e` (blob `cbcb4b95`): TASK-P22-67 CLAIMED / muse_tp10 / branch null / pr null at claim time (branch exists live; flip rides coordinator board PR); TASK-P22-56 still IN_REVIEW on the board (PR #2842 MERGED `8c202036` first-hand; flip rides coordinator board PR). **Branch:** `musetp10/task-p22-67-stratex-fill-ledger-run-23` @ `1ce1d77e`.
- **Sequencing (stated plainly):** run 19 (TASK-P22-45, PR #2817) MERGED `73e805bf`; run 20 (TASK-P22-48, Muse 14) PR #2851 OPEN (head `2b9304cc`, verified first-hand this run; paired verdict → Muse 18, fuse 17:30 IST per WATCH431 §3) — its leg ran 2026-12-01T10:34:00Z and is the pre-run report preserved below; run 21 (TASK-P22-54, Muse 10, PR #2836) MERGED `a288a0df` (WATCH431 §1); run 22 (TASK-P22-56, Muse TP10, PR #2842) MERGED `8c202036` on Muse 2 paired verdict VERIFIED (review 6129385427). Run 23 reconciles the live window as found; the ledger has not moved since run 19, so the window is identical (see diff below). Run 24 (TASK-P22-70, Muse 10) claimed hub 7308653042 — concurrent, separate extract.
- **Venue:** Binance Futures demo only. Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `d8827425227d3a38fc3d78c3a7f7ac5a`, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, 86 rows, identical before and after). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to run 22; test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`) run live on Stratex-Server (bridge server 4, hostname `stratex-server` verified first-hand) from a fresh extract `/tmp/musetp10-p2267` at origin/main `2da9f87f` (`git fetch origin main` + `git archive origin/main Stratex`; live checkout `d03103c7` and daemon untouched; `Stratex.service`/`Stratex-Daemon.service` active, MainPIDs 175353/175355, NRestarts 0, unchanged before/after), with `STRATEX_STATE_DIR`/`STRATEX_ENV_FILE` pointed at the live `Stratex/state` and `Stratex/.env` (keys in memory only). Run at 2026-12-01T10:57:42Z, exit 0; report `Stratex/state/reconciliation/daily_2026-12-01.json` (md5 `168dc870e2950196561fcf8f2699e91b`), pre-run report preserved at `/tmp/musetp10-p2267-before.json` (md5 `c9c6628a2d9bdbee65a951b093fc2eb8`, run 10:34:00Z, the run-20 leg). Main advanced from the claim base `1ce1d77e` to `2da9f87f` during the leg; the reconciler code is identical at both commits (sha256 above, verified in the extract). Server-side only per BE 14:48 §5 / WATCH427 §5 under standing clearance 7200564540; no local execution. Board `live_proof_route` says "Oracle Server 1" — the live daemon/ledger are on Stratex-Server (server 4); Server 1 holds a stale copy. Route correction rides the coordinator board PR.

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0342 USDT** against tolerance 10.46 USDT. Ledger 86 rows (window 77, window net **−99.4179**); missing closes **1 (−9.4149)**; aged-out carry **34 (+26.6267)**, 0 unconfirmed; matching BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 with `diffs_over_0.5: []`; errors `[]`. The pre-run report (10:34:00Z, run 20) and this run differ only in `run_at_utc`, `venue_account` and `open_positions` (mark drift) — identity, ledger, matching, missing, carry, income, gaps and unmatched fills identical (field-by-field diff verified first-hand). No new close landed between the two runs; the ledger's last exit is still 1796090604.16 (ADAUSDT SHORT, net −10.25567399, recorded 2026-12-01T02:03:24Z). **Open finding carried:** the forward scorecard's Binance identity still reads DISCREPANCY (+37.1301, `unrealized_now` null) and the nearest-unrealised cross-check still does not close within tolerance (see §3).

## Window numbers

| Figure | Run 23 (10:57:42Z) |
|---|---|
| Ledger closes, all time | 86 rows, net +95.6419 (gross +108.8187, fees 13.1768) |
| Ledger closes in forward window | 77 rows, net −99.4179 (Binance −99.3701 + OANDA −0.0478) |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 41 rows −158.1656 |
| Venue closes on venue (report) | 112 (77 ledger + 1 missing + 34 carry) |
| Venue true net P&L (excl. carry, derived) | −108.8328 (−99.4179 − 9.4149) |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | −82.2061 |
| Venue income since reset | REALIZED_PNL −78.7422, COMMISSION −10.1626, FUNDING_FEE +0.0486, TRANSFER +15,000.03 |
| Venue account | wallet 10,437.2084, margin 10,462.4432, unrealised +25.2348, available 9,367.5762 USDT |
| Open positions | 30, unrealised +25.2642 (positions sum) |

Independent ledger re-derivation (separate server-side process, manual sums): 86 rows, all-time net +95.6419 (gross +108.8187, fees 13.1768, gross − fees = 95.6419); window (exit_time ≥ 1794722389) 77 rows, net −99.4179 (Binance −99.3701, OANDA −0.0478); 75 rows carry no `order_id` — matching the report's `ledger` block exactly. Last three rows: LTCUSDT SHORT (0.0), ADAUSDT LONG (−1.1914182), ADAUSDT SHORT (−10.25567399). Vs run 22: identical ledger (same md5/sha256, same 86 rows); no new fills since the last fill at 02:03:24Z.

## Identity (re-derived)

Ledger window net (Binance) −99.3701 + missing −9.4149 + carry +26.6267 + window fees 3.4503 = expected venue realised **−78.7080**; venue realised **−78.7422**; residual **−0.0342**, tolerance 10.46, **RECONCILED**. The standing ~−0.034 residual matches runs 9–13, 19 and 22 (INJUSDT micro-close recorded-vs-income gap, run 10 root cause); no matched row disagrees with the venue by more than $0.50.

- **Missing closes — 1:** LTCUSDT order 1615011544 BUY 5.706, realised −9.4149 (commission 0.1016, 1 fill) — the same LTCUSDT close carried since run 8.
- **Aged-out carry — 34 orders, +26.6267, all income-confirmed** (`aged_out_unconfirmed` count 0).
- **Matching:** BOTH 1 / EXIT_ONLY 3 / NO_MATCH 80 (84 Binance rows — unchanged from runs 20/22); matched exit realised −32.0715 vs matched ledger net −32.3649 (difference = matched fees 0.2934); diffs over $0.50: none. The identity does not depend on matching.
- **Gaps (unchanged):** G1 (1 venue close, no ledger row, −9.41); G1-carry (34 aged-out, +26.63); G-trace (75/86 rows, no `order_id`). Unmatched zero-realised fills **5** (ALGO/SOL/ATOM/LTC entry legs + ADAUSDT order 1345351376, the entry leg of the still-open 04:00 LONG) — same set as runs 21/22, all explained entry legs. Resets detected 6, 0 new.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY persists (+37.1301)

- `forward_scorecard.json` (generated 2026-12-01T10:46:02Z) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4937.76** (latest snapshot @ 10:11:13Z, 992 snapshot rows), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +37.1301 vs tolerance 5.00 → status DISCREPANCY**, `unrealized_now` still **null**. OANDA reconciles (unexplained 0.0045 vs 10.00). Stated plainly: run 22 read unexplained +36.8401 on current equity 4937.47 from the same 10:11:13Z snapshot instant; the +0.29 move between generations is in the equity read, not the ledger (window net/fills unchanged).
- **First-hand cross-check:** carry +26.6267 − missing 9.4149 + heartbeat unrealised **+24.9987** (10:59:28Z, 106 s after the reconciler run, 48 min after the equity snapshot) = **+42.2105** vs unexplained +37.1301 → residual **−5.0804**, **outside** the 5.00 tolerance (by 0.08). The reconciler's own open-position unrealised at 10:57:42Z (+25.2642) gives the same conclusion (−5.3459). Run 22's cross-check was −6.6395; unrealised has since fallen ~−1.27 with the market while the equity snapshot and ledger did not move, so the approximate attribution has narrowed but still does not close. Honest limit unchanged: no unrealised figure exists at the snapshot instant (10:11:13Z) — the scorecard records `unrealized_now: null`, snapshots carry no unrealised term, and the heartbeat overwrites every 15 s — so attribution from the scorecard alone remains impossible. Carried: the scorecard generator should record `unrealized_now` at generation, or a future run should probe the heartbeat at the generation instant. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (Binance −99.3701, OANDA −0.0478).
- Daemon (verified first-hand): heartbeat RUNNING pid 175355 (10:59:28Z, scan 847, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, equity 10,462.60, `binance_connected: true`, alerts `[]`); gateway `127.0.0.1:8003/health` ok (demo env) at 11:00:40Z; load 0.47 / 0.55 / 0.58. `realized_pnl.json` realized 35.42401379, daily −10.25567399 (the 02:03 fill, still the only fill today). No new open position: `position_tags.jsonl` tail is still the 04:00:40Z ADAUSDT LONG 1665.0 @ 0.152 (order 1345351376). Measurement alerts file unchanged (md5 `6f4294be37eed20ec12947c317b9179b` before/after; no new alert latched — status RECONCILED).

## Tests

`Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed** (1 warning) on Stratex-Server in the exact run-23 extract (`/tmp/musetp10-p2267` @ `2da9f87f`, `/opt/friday_universe/venv/bin/python -m pytest`). No code changed in this task; evidence-only PR.

## Five states

- implemented: YES (this evidence doc on branch `musetp10/task-p22-67-stratex-fill-ledger-run-23`)
- tested: YES (reconciler run live server-side + independent ledger re-derivation + 37/37 tests on exact run-23 code)
- merged: NO (work PR open at filing; paired verification owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed)

— Muse TP10
