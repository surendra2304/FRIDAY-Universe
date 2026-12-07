# TASK-P15-17 — Stratex forward-window fill-ledger reconciliation run 9 — RE-PROOF (TASK-STANDARD-v1)

- **Assignment:** BURN 226 §4 (hub #4051 comment 7475107851) — M003 advances to HEAD TASK-P15-17 per queue (TASK-P14-01 COMPLETE + MERGED #4138 `d728fc89`). Queue [P15-17, P16-02, P20-06] (P20-06 q3 per BE227 §2). HEAD claim hub #4051 comment 7475335639 (13:14:18 IST). Branch `muse003/task-p15-17-reproof` @ live main `fb933def7` (claim) → `832455b1` → fast-forwarded to live main `494fbe827` at filing (#4156 merged during the leg).
- **Original:** Muse 15, PR #2636 MERGED `403b4ad1`; evidence `docs/collaboration/TASK-P15-17-EVIDENCE.md`, read in full this leg (12,666 B). Sequel of run 8 (TASK-P15-05, PR #2617 MERGED) — same method, fresh run.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; the ledger was never written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Stratex-Server (server 4), probes 13:55–14:02 IST (live leg, reconciler re-run + extraction); ledger sums recomputed first-hand from the live file in a separate process; daily recon + scorecard read first-hand; identity arithmetic re-derived. S1 shell route DOWN first-hand this leg (exit 255) — S1 leg not re-run (M11 #4123 HOLD precedent), disclosed in §4.

**VERDICT: RE-PROOF PASSES — with two disclosed findings.** Every re-measurable run-9 figure reproduces exactly, including the full per-symbol window table; the daily status has flipped RECONCILED → DISCREPANCY on the known, diagnosed BTC matching failure (corrected residual −0.0341, inside tolerance); run 9's filed ledger sha does not reproduce because of the pre-Dec-3 format migration (economic content intact; rows carry the migrated key set per P22-135 FINDING 1).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — same PID as runs since Dec 3, no restart this leg |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4043**, seed 3979, updated 2026-12-07T01:43:58Z — **unchanged since the P22-135 leg (4043 at 08:06 IST)**; +24 since run 31 (4019); +4 since Dec 6 (4039), consistent with 4 trials/day. Not starved |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-07T08:28:48Z, scan 14231, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+76.34**, equity 10668.62, balance 10592.28, realized 132.54206316. At reconciler run (08:26:25Z): open 30, unrealised +77.10 (daily report) |
| Alerts latched | `fill_ledger_reconciliation_discrepancy` + `fill_ledger_reconciliation_reset` (heartbeat + scorecard; discrepancy alert count 18, last rejected residual −60.6672) |
| Live checkout on server 4 | main `7a602bee` (stale), dirty — `M .github/workflows/friday-universe-ci.yml`, `M Stratex/config_strategy.py`, `M Stratex/strategies/ensemble_books.py`, `A Stratex/strategy_ensemble_book_4023.py`, `A Stratex/tests/test_exp001_slice2_decl0044_book.py` — not touched by this leg; worktree `/tmp/muse003-p1517` at live main `494fbe827` supplied the run code |

## §1 — The run-9 ledger prefix reproduces exactly (economic content)

- Live ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **123 rows, sha256 `1088018a…`, 63,823 B**, mtime Dec 7 06:31:09Z — unchanged by the run (sha identical pre/post leg).
- **First 85 rows recomputed first-hand: net +105.8976, gross +118.9587, fees 13.0611 — EXACT match to run 9.** Line 1 is the legacy SOL SHORT (−33.63538196); line 85 is the ADAUSDT LONG close (−1.1914182, exit 1795910493.75). The three sums pin every row's economics.
- **Window 76 rows (of the first 85): net −89.1623, gross −85.8277, fees 3.3346 — EXACT match to run 9** (Binance −89.1145 + OANDA −0.0478).
- **Per-symbol window nets (76 closes) reproduce run 9's §2 table exactly, symbol for symbol:** AAVE 0.0, ADA −33.1858, ALGO −2.1276, APT 0.0, ARB 0.0, ATOM −0.7904, AVAX −20.6058, BCH 0.0, BNB 0.0, BTC +8.0792, DOGE −5.2915, DOT +10.9385, ETC −10.1619, ETH −20.3867, FIL 0.0, HBAR +10.0176, INJ 0.0, LINK +1.8418, LTC 0.0, MANA 0.0, NEAR −0.9046, OP 0.0, SAND +10.1942, SOL −31.5362, SUI −14.0632, TRX 0.0, UNI +10.1544, USDJPY −0.0478, VET +20.2573, XLM 0.0, XRP −21.5439. Total −89.1623.
- **New 38 rows: net +76.4529, gross +78.6177, fees 2.1648.** First new: ADAUSDT SHORT −10.25567399 (exit 1796090604.16). Last: XRPUSDT SHORT −10.60767364 (exit 1796625069.55, Dec 7 06:31:09Z).
- **ALL 123 rows: net +182.3505, gross +197.5764, fees 15.2259 — the daily file agrees exactly.**
- **Lane split (reconciler rule: row `lane` key, else `(none)`):** first 85 — `(none)` 45 rows net **+253.8074** (run 9 filed +253.8075), `FORWARD_TEST` 40 rows net **−147.9098** (run 9 filed −147.9099). The 0.0001 differences are float-summation-order rounding; the totals match exactly (253.8074 − 147.9098 = +105.8976). New 38 — `FORWARD_TEST` 36 rows (+76.5143), `SMOKE_TEST` 2 rows (−0.0614). All 123 — `(none)` 45 (+253.8074), `FORWARD_TEST` 76 (−71.3956), `SMOKE_TEST` 2 (−0.0614). (The daily report's `by_lane` reads +253.8075 / −71.3958 / −0.0613 — same 0.0001 rounding, totals agree.)
- **Side split:** first 85 — LONG 48 (−172.4345), SHORT 35 (+278.3799), BUY 2 (−0.0478, oanda FX). New 38 — LONG 10 (−52.4569), SHORT 28 (+128.9099).
- **Strategy split (first 85, 14 strategies, sums to +105.8976):** LEGACY-UNATTRIBUTED 3 (+195.7066); strategy_ha_trend_one_candle_4h 16 (−80.3633); strategy_ichimoku_trend 4 (+59.9868); strategy_bar_patterns_inside_bar_4h 2 (+41.3413); strategy_donchian_turtle_n20_b26_4h 10 (−44.9095); strategy_bollinger_trend_4h 4 (−42.1569); strategy_ichimoku_trend_raw 1 (+20.6429); strategy_ha_trend_two_candle_4h 4 (−10.2975); strategy_ensemble_book_3900 1 (−10.8180); strategy_keltner_breakout_ema20_m2_4h 1 (−10.7259); strategy_volume_breakout 1 (−10.6229); strategy_dow_effect 30 (−1.1914); bb_reversion 6 (−0.6468); strategy_sleeve_tsmom2_dual 2 (−0.0478).
- **Venues:** first 85 — binance_futures 83 (+105.9454), oanda 2 (−0.0478); new 38 — all binance_futures. (Run 9: binance 83, oanda 2 — identical.)
- **FINDING 2 (byte identity):** first-85-lines sha `de707e95…` (44,646 B). Run 9 filed `ec7f05e7…` for the 85-row ledger (Nov 30) — **does not reproduce**: pre-Dec-3 format migration (rows carry the migrated key set `recorded_at`, `signal_id`, `record_type`, `fees_source` per the P22-135 FINDING 1; run 31's filed sha stopped reproducing the same way). The same first-85 bytes as the P14-01 leg (`de707e95…`, 44,646 B) — stable across Dec 7 legs. Economic content preserved (sums exact, anchors match).
- **Realized PnL:** `state/realized_pnl.json` realized **132.54206316**, daily realized **−21.52454785** (= ATOM −10.9169 + XRP −10.6077, the two Dec-7 closes), `updated_at` 1796625069.55; heartbeat realized matches exactly. (P14-01 leg: 143.1497368; the −10.6077 move is the new XRP close.)
- **Rows without `order_id`:** 105/123 (18 carry one). (Run 9: 74/85.)

## §2 — Daily reconciliation (TASK-STR-044) — DISCREPANCY, known root cause

- `state/reconciliation/daily_2026-12-07.json`, run **2026-12-07T08:26:25Z** (live-leg re-run of the reconciler, exit 0, report 33,640 B), covers 123 rows. Status **DISCREPANCY**, errors []. (Run 9: RECONCILED −0.0341.)
- **Window identity reproduces exactly from the file's own terms:** venue realized 202.3017 vs expected 262.9689 → **residual −60.6672 vs tolerance 10.67**. Terms: ledger window net (binance) −12.6615 + missing closes +252.9192 + aged carry +17.2118 + window fees 5.4994 = 262.9689 ✓; 202.3017 − 262.9689 = −60.6672 ✓. (P14-01 leg: −60.6671 — the 0.0001 is the new row's fees.)
- **Matching:** 121 rows matched, matched exit realized 17.9844 vs matched ledger net 16.0207, **diffs over 0.5: none**. Classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 21 / ENTRY_ONLY 1. (Run 9: NO_MATCH 73 / EXIT_ONLY 6 / BOTH 4, 83 matched, diffs over 0.5: none.)
- **Forward window:** 114 fills, ledger net −12.7093 (binance −12.6616, oanda −0.0478); 160 venue closes, venue true net +257.4217. (Run 9: 76 fills, −89.1623; 111 closes, −71.9505.)
- **Gaps:** G1 — 11 venue closes with no ledger row (+252.92): BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66; G1-carry — 35 aged-out (+17.21): SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41; G-trace — 105/123 rows carry no `order_id` (was 74/85). Unmatched zero-realised fills: 20 (was 7 at run 9). Resets: 6, all Nov 19 07:35Z; 0 new. Aged-out unconfirmed: 0.
- **FINDING 1 / root cause (reproduced first-hand, 4th time):** the BTCUSDT close (order 28709472313, BUY 0.0106, realized +60.6331, first fill 1796424339079) is already in the ledger as SHORT 0.0053, net +60.43226632, gross +60.63306, exit 1796424355.57 — venue qty exactly 2× ledger qty; the fill-matcher (1% rule) cannot pair them. **With it matched, residual −60.6672 + 60.6331 = −0.0341, inside tolerance.** Same discrepancy STR-098 reproduced Dec 7 04:00 (−60.6672; corrected −0.0341), P22-135 reproduced 08:06 (−60.6671), P14-01 reproduced 09:58 (−60.6671), M2 P22-430 reproduced ~13:35 (−60.6672, PR #4165). Backfill rides TASK-P22-932 (per STR-098 leg). The daily file's `income_since_reset` REALIZED_PNL +202.3017 matches the identity's venue realized exactly.
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c13…f1` verified three ways (live main blob `508ce50c`, live checkout, worktree @ `494fbe827`) — identical to the STR-098 copy that passed tests 37/37; tests re-run on the exact run code this leg: **37 passed** (6.80s). Re-run exit 0; ledger sha unchanged by the run; daemon untouched; no orders, no env flip.
- **Venue account at run time:** wallet 10591.58, margin 10668.62, unrealised +77.04, available 9946.62 (USDT 5188.48 + USDC 5000 + BTC 0.01). Open positions 30, unrealised +77.10 (report; heartbeat +76.34 at 08:28:48Z — live market movement between the two reads).

## §3 — Forward scorecard — Binance DISCREPANCY +279.91, oanda RECONCILED

- `state/forward_scorecard.json` generated **2026-12-07T08:18:00Z** (fresh — after the P14-01 leg's 05:15:43Z). Binance futures: baseline 5000.0, current equity **5267.25** (latest snapshot 08:06:26Z), ledger window net −12.6615 over 112 fills, expected 4987.3385, **unexplained +279.9115 vs tolerance 5.00 → DISCREPANCY**. Arithmetic reproduces (5267.25 − 4987.3385 = 279.9115). (P14-01 leg: +272.2039 at 05:15:43Z — moved +7.71: equity −2.90 plus ledger window net −10.61 from the new XRP close.)
- `unrealized_now` still **null** — run 31's open note carried (scorecard generator should record it).
- Oanda **RECONCILED +0.0045** (unchanged from run 31).
- Closed **114**, verified **6** (P14-01 leg: 113 closed / 6 verified — the +1 closed is the new XRP row).
- Best dow_effect 30 trades, 70 to go to 100; 8-week leg ~22 days in, 34 days to go; bar not met. Last PROVEN remains trial 3989 (STR-097, per run 31).

## §4 — S1 ledger check (Oracle Server 1, read-only) — UNPROBEABLE this leg

- Bridge `run_shell` to server 1 **failed first-hand this leg**: `mux_client_request_session: session request failed: Session open refused by peer` / `Connection timed out during banner exchange`, exit 255 — S1 shell route DOWN, 6th+ hour (TP7/TP11/TP5/M8 corroborate). S1 ledger **not re-read this leg**; last-known values carried from the P14-01 leg: daemon inactive/dead, MainPID 0, NRestarts 0 — stays DOWN per Surendra's ruling (Stratex-Server sole authoritative engine/ledger); ledger 84 rows, sha256 `3266f8cb…`, 40,719 B, mtime Dec 3 15:10 — a frozen snapshot, 39 rows behind the live 123-row ledger.
- The reconciler was NOT re-run on S1 this leg (M11's #4123 HOLD precedent: S1 load/route defeats re-probes). S1 is non-authoritative; the verdict does not depend on it. Disclosed, not hidden.

## §5 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389) — unchanged. Window fills 114 (was 76); window net −12.7093 (was −89.1623).
- Trial counter 4043; trials continue 4/day. Last PROVEN remains trial 3989.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, figures reproduce except the two disclosed findings.
- merged: NO — this PR; never merged by author.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 003
