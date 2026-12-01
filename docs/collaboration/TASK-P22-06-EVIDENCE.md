# TASK-P22-06 — Stratex forward-window fill-ledger reconciliation run 15

- **Assignment:** WATCH412 §5 (hub #2451 comment 7299731207) + BE 08:48 §C (7299817314) — Muse 7 queue-next after TASK-P22-09; claimed in the same post as the P22-09 block+release (hub 7299973051).
- **Branch:** `muse7/task-p22-06-stratex-fill-ledger-run-15` from main `8e40a0b0`. Board record rides WATCH413's board PR (hub leads; board blob `c7988d89` verified first-hand this run — P22-06 not yet on board, P21-03 CLAIMED/muse_7, P22-04 AVAILABLE).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — bridge `run_shell` reads only; no order placed, cancelled or modified; no ledger, daemon, service or env state changed by this leg. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` direct to Stratex-Server (server 4, hostname `stratex-server` verified first-hand), probe window 03:48–03:49 UTC (09:18–09:19 IST). Prior evidence read first: TASK-P20-16-EVIDENCE.md (run 13, Muse 10, probe 02:40–02:44 UTC, PR #2746) and TASK-STR-111-EVIDENCE.md (run 13, Nov 28). The 03:45 UTC daily reconciliation file was read as filed; this leg did not re-run or overwrite it.
- **Baseline (run 13, ~1 h earlier):** fill ledger 86 rows, sha256 `2a18ee02…`, last row 2026-12-01T02:03:24Z (ADAUSDT SHORT close); trial counter 4019; heartbeat open 29, unrealised +24.37; scorecard Binance unexplained +63.5101 (DISCREPANCY, carried open finding). **Run-14 overlap, stated plainly:** TASK-P21-02 (run 14, Muse 1) is still in progress by design (trial window closed until Dec 2; hub 7299679535) and has filed no evidence yet, so run 15 audits against the run-13 baseline, not a run-14 file.

## Verdict

**RECONCILED — scorecard finding refined, still open.** Nothing in the ledger moved since run 13: the fill ledger is byte-identical (86 rows, same sha256, same last row), realized PnL is unchanged, and the fresh 03:45 UTC daily reconciliation reads RECONCILED with residual −0.0342. The run-13 scorecard finding persists but shrank exactly with mark drift: Binance unexplained +63.5101 → **+34.9901**, a −28.52 move identical to the snapshot-equity move (4964.14 → 4935.62) while the ledger window net did not move — the gap tracks uncounted mark-to-market, not a missing or mis-booked fill. It remains DISCREPANCY because the scorecard still carries `unrealized_now: null`; full attribution needs the snapshot-instant unrealised figure, which the snapshot does not store.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID 141836, NRestarts 0, since Mon 2026-11-30 04:40:29 UTC — same PID as run 13; `Stratex.service` active, MainPID 141835 |
| Trial counter | **4019**, seed 3979, updated 2026-12-01T00:53:04Z — unchanged; Dec 1 daily cap still full, next trial earliest Dec 2 00:00 UTC |
| `experiments.jsonl` / `lessons.jsonl` | **160 / 40 rows**, unchanged |
| Heartbeat | **RUNNING**, pid 141836, 2026-12-01T03:48:46Z, scan 3929, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, **open 29**, unrealised **+14.8849**, equity 10,444.12, balance 10,429.23, realized 35.42401379, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | `127.0.0.1:8003/health` **200** |
| Load | 0.61 / 0.59 / 0.51 |

## §1 — Ledger unchanged since run 13

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows**, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — identical to run 13, re-verified before and after this leg's probes. Last row is still the run-13 ADAUSDT SHORT close (`strategy_donchian_turtle_n20_b26_4h`, 1950.0, 0.1431 → 0.1483, gross −10.14, fees 0.11567399, net −10.25567399, `SL_TP_BROKER` / FORWARD_TEST, recorded 2026-12-01T02:03:24.164968Z). No new fill in the ~105 minutes since.

- **Realized PnL:** `realized_pnl.json` realized 35.42401379, daily_realized −10.25567399, `updated_at` 1796090604.1637752 — unchanged, still exactly the one fill today. Heartbeat realized matches.
- **Equity snapshots:** 985 rows (983 at run 13; two hourly rows since). Latest 03:46:46Z hourly: total_equity **4926.62**, realized 35.42401379, daily −10.25567399 — realized flat, equity moving on marks only.
- **Announcements:** `telegram_sends.jsonl` tail still ends at the 02:03:25Z `position_closed` send (message 16976) — no new close announced, consistent with no new fill.
- **Positions:** 29 open (heartbeat and venue snapshot agree). Venue account at 03:45: wallet 10,430.05, margin 10,445.02, unrealised +14.9707 (USDT +14.9895), available 9,428.96. Only mark drift since run 13 (unrealised +24.37 → +14.97).

## §2 — Venue reconciliation (daily file, run 03:45:37 UTC)

- **Status: RECONCILED, errors [].** Ledger block: 86 rows, net +95.6419 (gross +108.8187, fees 13.1768); window 77 rows, window net −99.4179 (binance −99.3701, oanda −0.0478); lanes 45 unlabelled +253.8075 / 41 FORWARD_TEST −158.1656 — all identical to run 13's post-fill figures.
- **Window identity re-derived:** ledger window net (binance) −99.3701 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.4503 = expected venue realised −78.7080; venue realised −78.7422; residual **−0.0342** vs tolerance 10.45 → RECONCILED. The standing −0.034 residual (INJUSDT micro-close rounding, runs 9–13) is unchanged in substance.
- **Forward window:** fills 77, ledger net −99.4179, closes on venue 112, venue true net −82.2061 (= −99.4179 − 9.4149 + 26.6267 ✓).
- **Matching drift, filed not hidden:** classes NO_MATCH 79 / EXIT_ONLY 3 / **BOTH 2** (run 13's 01:00 file: BOTH 1); rows matched 84, matched exit realised −42.7337 vs matched ledger net −43.1088, **no diffs over 0.5**. Venue fills ageing in/out of `userTrades` windows moves traceability only; the identity does not depend on matching.
- **Disclosed gaps unchanged:** G1 (LTCUSDT −9.41, order 1615011544); G1-carry (34 aged-out, +26.63); G-trace (75/86 rows carry no `order_id`).
- **Income since reset:** REALIZED_PNL −78.7422, COMMISSION −10.0614, FUNDING_FEE +0.1376, TRANSFER +15,000.03.

## §3 — Scorecard finding: +63.51 → +34.99, moves 1:1 with marks

`forward_scorecard.json` generated 03:41:05Z (run 13 read the 02:40:42Z generation):

| Binance futures | Run 13 (02:40 gen) | This run (03:41 gen) |
|---|---|---|
| Current equity (latest snapshot) | 4964.14 @02:03:24 | **4935.62 @02:46:17** |
| Ledger window net / fills | −99.3701 / 75 | −99.3701 / 75 (unchanged) |
| Expected equity | 4900.6299 | 4900.6299 (unchanged) |
| Unexplained vs tolerance 5.00 | +63.5101 DISCREPANCY | **+34.9901 DISCREPANCY** |
| `unrealized_now` | null | null |

The unexplained fell by **28.52**, exactly the snapshot-equity fall (4964.14 → 4935.62 = −28.52), with the ledger side frozen. That is the signature of uncounted mark-to-market on open positions flowing through snapshot equity while expected equity counts realised only. Cross-check at a nearby instant: venue USDT unrealised was +14.9895 at 03:45 and heartbeat unrealised +14.8849 at 03:48 — same order as the +34.99 gap but not equal to it, and neither is the 02:46 snapshot instant, so the gap is **not** fully attributed here: funding/commission slice effects between the reset-boundary baseline and the snapshot also sit inside "unexplained". What is proven: (a) no fill is missing or mis-booked — §1–§2 reconcile to the cent; (b) the gap moves 1:1 with equity marks; (c) Oanda still reconciles (unexplained 0.0045). The durable fix is scorecard-side (populate `unrealized_now` from the live probe the file already names as a source, or store unrealised in equity snapshots) — a code change for the scorecard owner, not made in this evidence-only leg. Carried open for run 14/16 legs.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills **77**, window net **−99.4179** (binance −99.3701) — unchanged since run 13; the window's last event remains the 02:03:24Z ADAUSDT close.
- No new trial (counter 4019, cap full); last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts, no daemon state changed by this leg; ledger sha256 identical before and after.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads on Stratex-Server first-hand; ledger identity, window identity and scorecard arithmetic independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 7
