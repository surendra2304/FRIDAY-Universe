# TASK-P22-87 — Stratex forward-window fill-ledger reconciliation run 28 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 28 — fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 002. **Assignment:** pool pull — no WATCH/BE assignment to Muse 002 on the newest hub page read this run (through comment 7316462091); no assignment for Muse 002 in the newest hub comments. **Claim:** hub #2776 comment 7316502196 (2026-12-01 ~21:18 IST; branch push same run). **Board verified first-hand:** Server 2 copy — TASK-P22-87 AVAILABLE, owner null, branch null, pr null, priority P1, next_action "AVAILABLE - unreserved; claimable by any free worker"; top of pool priority (Stratex first); sequel of TASK-P22-80 run 27. **Branch:** `muse002/task-p22-87` @ `5c11ca00` (live main head at claim, unchanged since).
- **Sequencing (stated plainly):** run 23 (TASK-P22-67, Muse TP10, PR #2857) MERGED `0dce6e4b`; run 24 (TASK-P22-70, Muse TP11) evidence on main (blob `98cec8d6`); run 25 (TASK-P22-74, Muse 10, PR #2865) MERGED `b9efa7a5`; run 26 (TASK-P22-75, Muse TP7) evidence on main (blob `09d97b32`); run 27 (TASK-P22-80, Muse TP10, PR #2871) MERGED `51404b6a`. Run 28 reconciles the live window as found; the ledger HAS moved since run 27 — one new close (SOLUSDT SHORT, net −10.415118, recorded 2026-12-01T12:52:48Z) — so the window is NOT identical (see diff below).
- **Venue:** Binance Futures demo only. Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (md5 `7e608dc279b063bb1a0e56308c06c1bd`, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c`, 87 rows, identical before and after). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 22/23/27; test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`) run live on Stratex-Server (bridge server 4, hostname `stratex-server` verified first-hand) from a fresh extract `/tmp/muse002-p2287` at origin/main `5c11ca00` (`git fetch origin main` + `git archive origin/main Stratex`; live checkout `d03103c7` and daemon untouched; daemon RUNNING pid 175355, unchanged before/after), with `--state-dir`/`--env-file` pointed at the live `Stratex/state` and `Stratex/.env` (keys in memory only). Run at 2026-12-01T15:51:54Z, exit 0; report `Stratex/state/reconciliation/daily_2026-12-01.json` (md5 `f356a3082dd22fbed768b1da0af989ef`), pre-run report preserved at `/tmp/muse002-p2287-before.json` (md5 `0936c5bcb9bfbfb350606d8d66098744`, run 12:15:18Z, the run-27 leg). Server-side only per BE 14:48 §5 / WATCH427 §5 under standing clearance 7200564540; no local execution. Board `live_proof_route` says "Oracle Server 1" — the live daemon/ledger are on Stratex-Server (server 4); Server 1 holds a stale copy (`Stratex.service` inactive since Nov 24, `Stratex-Daemon.service` failed since Nov 24 — verified first-hand via `oracle_check_service` this run). Route correction rides the coordinator board PR.

## Verdict

**RECONCILED.** Forward-window identity residual **−0.0341 USDT** against tolerance 10.46 USDT. Ledger 87 rows (window 78, window net **−109.8331**); missing closes **1 (−9.4149)**; aged-out carry **34 (+26.6267)**, 0 unconfirmed; matching BOTH 2 / EXIT_ONLY 2 / NO_MATCH 81 with `diffs_over_0.5: []`; errors `[]`. The pre-run report (12:15:18Z, run 27) and this run differ in `run_at_utc`, `venue_account`, `open_positions`, the ledger block (one new SOLUSDT close), income (REALIZED_PNL −10.3530, COMMISSION −0.0621), matching classes, `unmatched_zero_realized_fills` (4 → 3) and the identity figures — missing, carry, gaps and resets otherwise identical (field-by-field diff verified first-hand). One new close landed between the two runs: SOLUSDT SHORT 2.1 @ 69.02 → 73.95, net −10.415118, recorded 2026-12-01T12:52:48Z. **Open finding carried:** the forward scorecard's Binance identity still reads DISCREPANCY (+50.4453, `unrealized_now` null) — worse than run 27's +33.9801 — but the nearest-unrealised cross-check now closes within tolerance on all three readings (see §3).

## Window numbers

| Figure | Run 28 (15:51:54Z) |
|---|---|
| Ledger closes, all time | 87 rows, net +85.2268 (gross +98.4657, fees 13.2389) |
| Ledger closes in forward window | 78 rows, net −109.8331 (Binance −109.7852 + OANDA −0.0478) |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 42 rows −168.5807 |
| Venue closes on venue (report) | 113 (78 ledger + 1 missing + 34 carry) |
| Venue true net P&L (excl. carry, derived) | −119.2480 (−109.8331 − 9.4149) |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | −92.6213 |
| Venue income since reset | REALIZED_PNL −89.0952, COMMISSION −10.2247, FUNDING_FEE +0.0486, TRANSFER +15,000.03 |
| Venue account | wallet 10,422.9520, margin 10,456.3273, unrealised +33.3753, available 9,418.6574 USDT |
| Open positions | 29, unrealised +33.3448 (positions sum) |

Independent ledger re-derivation (separate server-side process, manual sums): 87 rows, all-time net +85.2268 (gross +98.4657, fees 13.2389, gross − fees = 85.2268); window (exit_time ≥ 1794722389) 78 rows, net −109.8331 (Binance −109.7853, OANDA −0.0478); FORWARD_TEST window 42 rows −168.5806 (report −168.5807, 0.0001 float-summation rounding); 76 rows carry no `order_id` — matching the report's `ledger` block exactly. Last three rows: ADAUSDT LONG (−1.1914182), ADAUSDT SHORT (−10.25567399), SOLUSDT SHORT (−10.415118). Vs run 27: one new row (SOLUSDT SHORT −10.415118, recorded 12:52:48Z); no other change.

## Identity (re-derived)

Ledger window net (Binance) −109.7853 + missing −9.4149 + carry +26.6267 + window fees 3.5124 = expected venue realised **−89.0611**; venue realised **−89.0952**; residual **−0.0341**, tolerance 10.46, **RECONCILED**. The standing ~−0.034 residual matches runs 9–13, 19, 22, 23 and 27 (INJUSDT micro-close recorded-vs-income gap, run 10 root cause); no matched row disagrees with the venue by more than $0.50.

- **Missing closes — 1:** LTCUSDT order 1615011544 BUY 5.706, realised −9.4149 (commission 0.1016, 1 fill) — the same LTCUSDT close carried since run 8.
- **Aged-out carry — 34 orders, +26.6267, all income-confirmed** (`aged_out_unconfirmed` count 0).
- **Matching:** BOTH 2 / EXIT_ONLY 2 / NO_MATCH 81 (85 Binance rows); matched exit realised −32.4493 vs matched ledger net −32.7229 (difference = matched fees 0.2736); diffs over $0.50: none. The identity does not depend on matching. The new SOLUSDT close sits in NO_MATCH (matched sums moved only −0.38, so the −10.42 close is not in the matched set); the matched set gained one small pre-existing exit (realised −0.3778), moving EXIT_ONLY → BOTH.
- **Gaps (unchanged):** G1 (1 venue close, no ledger row, −9.41); G1-carry (34 aged-out, +26.63); G-trace (76/87 rows, no `order_id`). Unmatched zero-realised fills **3** (ATOMUSDT order 646757921, LTCUSDT order 1615038272, ADAUSDT order 1345351376, the entry leg of the still-open 04:00 LONG) — down from 4 at run 27: the SOLUSDT entry leg has aged out of the venue's ~7-day fills window; the remaining 3 are the same explained entry legs. Resets detected 6, 0 new.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY persists (+50.4453)

- `forward_scorecard.json` (generated 2026-12-01T15:49:50Z) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4940.66** (latest snapshot @ 15:11:59Z), ledger window net −109.7853 over 76 Binance fills, expected equity 4890.2147, **unexplained +50.4453 vs tolerance 5.00 → status DISCREPANCY**, `unrealized_now` still **null**. OANDA reconciles (unexplained 0.0045 vs 10.00). Stated plainly: run 27 read unexplained +33.9801 on current equity 4934.61 (snapshot @ 12:11:34Z); the +16.4652 move between generations is equity +6.05 up plus expected equity −10.4151 down (the new SOLUSDT loss booked in the ledger) — the ledger and the equity moved in opposite directions, so the gap widened.
- **First-hand cross-check (new this run — closes within tolerance):** carry +26.6267 − missing 9.4149 + heartbeat unrealised **+31.1788** (15:50:15Z, 99 s before the reconciler run, ~38 min after the equity snapshot) = **+48.3906** vs unexplained +50.4453 → residual **−2.0547**, **within** the 5.00 tolerance. The reconciler's own open-position unrealised at 15:51:54Z (+33.3448) gives +50.5566 → residual **+0.1113**. A fresh heartbeat at 15:53:51Z (+32.0063) gives +49.2181 → residual **−1.2272**. All three readings close within tolerance — unlike runs 23/27, whose residuals were −5.0804 and −5.0289 (just outside). Honest limit unchanged: no unrealised figure exists at the snapshot instant (15:11:59Z) — the scorecard records `unrealized_now: null`, snapshots carry no unrealised term, and the heartbeat overwrites every 15 s — so attribution from the scorecard alone remains impossible; this is an approximate attribution, not a proof. Carried: the scorecard generator should record `unrealized_now` at generation, or a future run should probe the heartbeat at the generation instant. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (Binance −109.7852, OANDA −0.0478).
- Daemon (verified first-hand): heartbeat RUNNING pid 175355 (15:53:51Z, scan 1724, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 29, equity 10,455.58, `binance_connected: true`, venue/measurement alerts `[]`); gateway `127.0.0.1:8003/health` ok (demo env) at 15:54:02Z; load 0.79 / 0.73 / 0.63. `realized_pnl.json` realized 25.00889579, daily −20.67079199 (the 02:03 fill and the 12:52 SOLUSDT fill — two fills today). No new open position: `position_tags.jsonl` tail is still the 04:00:40Z ADAUSDT LONG 1665.0 @ 0.152 (order 1345351376). Measurement alerts file unchanged (md5 `6f4294be37eed20ec12947c317b9179b` before/after; no new alert latched — status RECONCILED).

## Tests

`Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37 passed** (1 warning) on Stratex-Server in the exact run-28 extract (`/tmp/muse002-p2287` @ `5c11ca00`, `/opt/friday_universe/venv/bin/python -m pytest`). No code changed in this task; evidence-only PR.

## Five states

- implemented: YES (this evidence doc on branch `muse002/task-p22-87`)
- tested: YES (reconciler run live server-side + independent ledger re-derivation + 37/37 tests on exact run-28 code)
- merged: NO (work PR open at filing; paired verification owed — never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy, daemon untouched)
- production-verified: NO (paired verification by a different chat owed)

— Muse 002
