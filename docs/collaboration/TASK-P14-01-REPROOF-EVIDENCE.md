# TASK-P14-01 — Stratex forward-window fill-ledger reconciliation run 7 — RE-PROOF (TASK-STANDARD-v1)

- **Assignment:** BE219 assigned Muse 003 HEAD TASK-P14-01 at 09:09:40 IST, first-in-time (WATCH745 §3, BE220 §2, WATCH746 §5); my TASK-P22-903 claim (hub #4051 comment 7471020161, 09:11:11 IST) is WITHDRAWN per that ruling, P22-903 returns to the AVAILABLE pool. Queue [P14-01, P15-17, P16-02]. HEAD claim hub #4051 comment 7471766407 (09:57:23 IST). Branch `muse003/task-p14-01-reproof` @ live main `a8a29897` (claim), fast-forwarded to live main `8de3e0cb` at filing.
- **Original:** Muse 4, PR #2598 MERGED `8262fbcd`; evidence `docs/collaboration/TASK-P14-01-EVIDENCE.md`, read in full this leg (blob `cebbcf87…`, 21,563 B). Sequel of run 6 (TASK-P11-17, PR #2544 MERGED `5cdec1df`) — same method, fresh run.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; the ledger was never written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Stratex-Server (server 4), probes 09:58–09:59 IST (live leg, reconciler re-run) + 10:58–11:07 IST (leg4 extraction); ledger sums recomputed first-hand from the live file; daily recon + scorecard read first-hand; identity arithmetic re-derived. S1 ledger check via bridge `run_shell` to Oracle Server 1 (server 1), read-only.

**VERDICT: RE-PROOF PASSES — with two disclosed findings.** Every re-measurable run-7 figure reproduces exactly; the daily status has flipped RECONCILED → DISCREPANCY on the known, diagnosed BTC matching failure (corrected residual −0.0340, inside tolerance); run 7 filed no ledger sha, so byte identity is not re-provable from the orig record (economic content intact; rows carry the migrated key set per P22-135 FINDING 1).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — same PID as runs since Dec 3, no restart this leg |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4043**, seed 3979, updated 2026-12-07T01:43:58Z — **unchanged since the P22-135 leg (4043 at 08:06 IST)**; +24 since run 31 (4019); +4 since Dec 6 (4039), consistent with 4 trials/day. Not starved |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-07T05:27:59Z, scan 13761, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised **+65.53**, equity 10665.08, balance 10599.54, realized 143.1497368. At live leg (04:31:11Z): scan 13612, open 30, unrealised +75.75, equity 10668.87, balance 10593.12 |

## §1 — The run-7 ledger prefix reproduces exactly (economic content)

- Live ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **122 rows, sha256 `e3b21c38…`, 63,328 B**, mtime Dec 7 00:31 — unchanged across the live leg and all leg4 reads.
- **First 85 rows recomputed first-hand: net +105.8976, gross +118.9587, fees 13.0611 — EXACT match to run 7.** Line 1 is the legacy SOL SHORT (−33.63538196); line 85 is the ADAUSDT LONG close (−1.1914182, exit 1795910493.75). The three sums pin every row's economics.
- **Window 76 rows (of the first 85): net −89.1623, gross −85.8277, fees 3.3346 — EXACT match to run 7** (Binance −89.1145 + OANDA −0.0478).
- **New 37 rows: net +87.0606, gross +89.1711, fees 2.1105.** First new: ADAUSDT SHORT −10.25567399 (exit 1796090604.16). Last: ATOMUSDT SHORT −10.91687421 (exit 1796603480.99, Dec 7 00:31:20Z).
- **ALL 122 rows: net +192.9582, gross +208.1298, fees 15.1716 — the daily file agrees exactly.**
- **Lane split (reconciler rule: row `lane` key, else `(none)`):** first 85 — `(none)` 45 rows net **+253.8074** (run 7 filed +253.8075), `FORWARD_TEST` 40 rows net **−147.9098** (run 7 filed −147.9099). The 0.0001 differences are float-summation-order rounding; the totals match exactly (253.8074 − 147.9098 = +105.8976). New 37 — `FORWARD_TEST` 35 rows (+87.1220), `SMOKE_TEST` 2 rows (−0.0614). All 122 — `(none)` 45 (+253.8074), `FORWARD_TEST` 75 (−60.7879), `SMOKE_TEST` 2 (−0.0614).
- **Side split:** first 85 — LONG 48 (−172.4345), SHORT 35 (+278.3799), BUY 2 (−0.0478, oanda FX). New 37 — LONG 10 (−52.4569), SHORT 27 (+139.5176).
- **Strategy split (first 85, 14 strategies, sums to +105.8976):** LEGACY-UNATTRIBUTED 3 (+195.7066); strategy_ha_trend_one_candle_4h 16 (−80.3633); strategy_ichimoku_trend 4 (+59.9868); strategy_bar_patterns_inside_bar_4h 2 (+41.3413); strategy_donchian_turtle_n20_b26_4h 10 (−44.9095); strategy_bollinger_trend_4h 4 (−42.1569); strategy_ichimoku_trend_raw 1 (+20.6429); strategy_ha_trend_two_candle_4h 4 (−10.2975); strategy_ensemble_book_3900 1 (−10.8180); strategy_keltner_breakout_ema20_m2_4h 1 (−10.7259); strategy_volume_breakout 1 (−10.6229); strategy_dow_effect 30 (−1.1914); bb_reversion 6 (−0.6468); strategy_sleeve_tsmom2_dual 2 (−0.0478).
- **Venues:** first 85 — binance_futures 83 (+105.9454), oanda 2 (−0.0478); new 37 — all binance_futures. (Run 7: binance 83, oanda 2 — identical.)
- **FINDING 2 (byte identity):** first-85-lines sha `de707e95…` (44,646 B). Run 7 filed no ledger sha, so byte identity is not re-provable from the orig record. Rows carry the migrated key set (`recorded_at`, `signal_id`, `record_type`, `fees_source`) per the P22-135 FINDING 1 (pre-Dec-3 format migration; Dec 3 14:12 `.bak`, 96 rows, same new key set). Economic content preserved (sums exact, anchors match).
- **Realized PnL:** `state/realized_pnl.json` realized **143.1497368**, daily realized **−10.91687421** (= newest ATOM close), `updated_at` 1796603480.99; heartbeat realized matches exactly.
- **Rows without `order_id`:** 104/122 (18 carry one). (Run 7: 74/85.)

## §2 — Daily reconciliation (TASK-STR-044) — DISCREPANCY, known root cause

- `state/reconciliation/daily_2026-12-07.json`, run **2026-12-07T04:28:38Z** (live-leg re-run of the reconciler, exit 0, report 33,663 B), covers 122 rows. Status **DISCREPANCY**, errors []. (Run 7: RECONCILED −0.0341.)
- **Window identity reproduces exactly from the file's own terms:** venue realized 212.8551 vs expected 273.5222 → **residual −60.6671 vs tolerance 10.67**. Terms: ledger window net (binance) −2.0539 + missing closes +252.9192 + aged carry +17.2118 + window fees 5.4451 = 273.5222 ✓; 212.8551 − 273.5222 = −60.6671 ✓.
- **Matching:** 120 rows matched, matched exit realized 28.5378 vs matched ledger net 26.6283, **diffs over 0.5: none**. Classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 20 / ENTRY_ONLY 1. (Run 7: NO_MATCH 72 / EXIT_ONLY 6 / BOTH 5, 83 matched, diffs over 0.5: none.)
- **Forward window:** 113 fills, ledger net −2.1017 (binance −2.0539, oanda −0.0478); 159 venue closes, venue true net +268.0293. (Run 7: 76 fills, −89.1623; 111 closes, −71.9505.)
- **Gaps:** G1 — 11 venue closes with no ledger row (+252.92): BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66; G1-carry — 35 aged-out (+17.21): SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41; G-trace — 104/122 rows carry no `order_id` (was 74/85). Unmatched zero-realised fills: 20 (was 7 at run 7). Resets: 6, all Nov 19 07:35Z; 0 new.
- **FINDING 1 / root cause (reproduced first-hand, 3rd time):** the BTCUSDT close (order 28709472313, BUY 0.0106, realized +60.6331, first fill 1796424339079) is already in the ledger as SHORT 0.0053, net +60.43226632, gross +60.63306, exit 1796424355.57 — venue qty exactly 2× ledger qty; the fill-matcher (1% rule) cannot pair them. **With it matched, residual −60.6671 + 60.6331 = −0.0340, inside tolerance.** Same discrepancy STR-098 reproduced Dec 7 04:00 (−60.6672; corrected −0.0341; 0.0001 rounding) and P22-135 reproduced 08:06 (−60.6671; corrected −0.0340). Backfill rides TASK-P22-932 (per STR-098 leg). The daily file's `income_since_reset` REALIZED_PNL +212.8551 matches the identity's venue realized exactly.
- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c13…f1` verified against live main blob `508ce50c` — identical to the STR-098 copy that passed tests 37/37. Re-run exit 0; ledger sha unchanged by the run; daemon untouched; no orders, no env flip.

## §3 — Forward scorecard — Binance DISCREPANCY +272.20, oanda RECONCILED

- `state/forward_scorecard.json` generated **2026-12-07T05:15:43Z** (fresh — after the P22-135 leg's 02:28:58Z). Binance futures: baseline 5000.0, current equity **5270.15** (latest snapshot 05:05:35Z), ledger window net −2.0539 over 111 fills, expected 4997.9461, **unexplained +272.2039 vs tolerance 5.00 → DISCREPANCY**. Arithmetic reproduces (5270.15 − 4997.9461 = 272.2039). (P22-135 leg: +277.0139 at 02:28:58Z — moved −4.81 as the equity snapshot moved 5274.96 → 5270.15; Dec 6 P22-253 leg: +277.027.)
- `unrealized_now` still **null** — run 31's open note carried (scorecard generator should record it).
- Oanda **RECONCILED +0.0045** (unchanged from run 31); oanda_practice RECONCILED 0.0.
- Closed **113**, verified **6** (P22-135: 112 closed / 6 verified). Verified entrants: ts_momentum_roc42_4h 1/2, ha_trend_two_candle_4h 1/6, ha_trend_one_candle_4h 1/24, sleeve:best_per_class 1/2, smoke-test-p0-deploy 1/1, smoke-test-p22-592 1/1.
- Best dow_effect 30 trades, 70 to go to 100; 8-week leg ~22 days in (21.97), 34.03 days to go; bar not met. Last PROVEN remains trial 3989 (STR-097, per run 31).

## §4 — S1 ledger check (Oracle Server 1, read-only)

- `Stratex-Daemon.service` on S1: **inactive, dead, MainPID 0, NRestarts 0** — stays DOWN per Surendra's ruling (Stratex-Server sole authoritative engine/ledger). No restart, no change by this leg.
- S1 ledger copy: **84 rows, sha256 `3266f8cb…`, 40,719 B, mtime Dec 3 15:10** — a frozen snapshot, 38 rows behind the live 122-row ledger. (Run 7: 80 rows, net +138.7507, reconciled with the same residual −0.0341; S1 gained 4 rows Nov 30 → Dec 3, then froze.)
- S1 load storm at probe (load 36.39/36.01/34.16, ~10:58 IST) — the reconciler was NOT re-run on S1 this leg (M11's #4123 HOLD precedent: S1 load defeats re-probes). S1 is non-authoritative; the verdict does not depend on it. Run 7's S1 identity agreed with live to the cent on the venue realised side; that cross-check is not re-run this leg for the load reason above — disclosed, not hidden.

## §5 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389) — unchanged. Window fills 113 (was 76); window net −2.1017 (was −89.1623).
- Trial counter 4043; trials continue 4/day. Last PROVEN remains trial 3989.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, figures reproduce except the two disclosed findings.
- merged: NO — this PR; never merged by author.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 003
