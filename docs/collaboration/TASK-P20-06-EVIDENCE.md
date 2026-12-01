# TASK-P20-06 — Stratex forward-window fill-ledger reconciliation run 12

- **Task:** Stratex: forward-window fill-ledger reconciliation run 12 — daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 18. **Assignment:** WATCH407 §3 / BE 05:48 §C (hub #2451 comments 7296252622 / 7295982853). **Claim:** hub #2451 comment 7299004705 (2026-12-01 08:17:51 IST). **Branch:** `muse18/task-p20-06-stratex-fill-ledger-recon-run12` from live main `ae6a2a05`, rebased onto current main `8e40a0b0` before this PR.
- **Grant:** WATCH411 §4(b) (hub #2451 comment 7299091794) — run_shell grant ask ANSWERED, settled under ruling 7192682851; M18 proceeds on TASK-P20-06. Read-only reconciler + independent re-sum on Stratex-Server via bridge `run_shell` (server 4, direct). Server-side keys never copied; no env flips, no writes. The leg was parked on the grant from claim (08:17 IST) until WATCH411 landed (~08:19 IST); no shell was attempted before the grant.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on Stratex-Server, plus an independent end-to-end re-sum of the ledger (every row parsed and re-summed server-side; totals reproduce the reconciler report exactly). Same method as runs 7–11 and 13 (P14-01, P15-05, P15-17, P19-01, P19-17, P20-16). Prior evidence read first: TASK-P20-16-EVIDENCE.md (run 13, PR #2746, Muse 10, probe 02:40–02:44 UTC) and TASK-P19-17-EVIDENCE.md (run 11, PR #2698, Muse 18). Probe times this leg: 03:43–03:47 UTC (09:13–09:17 IST).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Board:** CLAIMED / muse_18, P1. Board flip rides the coordinator board PR (no board hunk in this work PR).

## Verdict

**RECONCILED — with one carried finding.** The live STR-044 reconciler run at 03:45:37 UTC reads RECONCILED, residual **−0.0342 USDT** against a tolerance of 10.45 USDT; no matched row disagrees with the venue by more than $0.50. The ledger is byte-identical to run 13 (86 rows, sha256 `2a18ee02…d96f`) — no new fills since run 13; the fresh run re-verifies the venue side at a new instant (venue realised moved exactly by the run-13 fill's gross, −10.14). **Carried finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY (unexplained +34.99 vs a 5.00 tolerance), narrowed from +63.51 in run 13 — new evidence this leg shows the gap moving 1:1 with the equity snapshot while the ledger is unchanged (§3). Carried for the run-14 leg (Muse 1, TASK-P21-02).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server (live) |
|---|---|
| Host | `stratex-server` (13.211.78.20) |
| `Stratex-Daemon.service` | **active, running**, MainPID 141836, NRestarts 0, `ActiveEnterTimestamp` Mon 2026-11-30 04:40:29 UTC (same PID as runs 1–13) |
| `Stratex.service` | **active** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04Z — unchanged since run 13; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 141836, 2026-12-01T03:46:27Z, scan 3921, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised +14.84, equity 10,444.74, balance 10,429.89, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** |
| Load at probe time | 0.72 / 0.58 / 0.50 — gate open (threshold 1.4) |
| Kill switch (run 13, unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` |

## §1 — The ledger (live, Stratex-Server)

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows** (was 85 at the 01:00 daily run), sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — **byte-identical to run 13**. Last row recorded **2026-12-01T02:03:24.164968Z** (the ADAUSDT SHORT close, −10.25567399, verified in run 13 §1: arithmetic re-derived, telegram `position_closed` 02:03:25Z, open 30 → 29). No new fills since run 13.

- **Independent re-sum (this leg):** every row parsed and re-summed server-side (all 86 rows): net **+95.6419**, gross 108.8187, fees 13.1768; window 77 rows, window net **−99.4179**; lanes (none) 45 / FORWARD_TEST 41; venues Binance 84 / Oanda 2; rows without `order_id` **75** — reproduces the reconciler report exactly.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (exactly the run-13 fill — the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.424013790000004 matches ✓. Unchanged since run 13.
- **Equity snapshot:** the 02:03:24.428979Z row (trigger `fill`) reads total_equity **4964.14** (binance_futures 4964.14), realized 35.42401379, daily realized −10.25567399 ✓; the latest hourly row 02:46:17.899081Z reads 4935.62. Both unchanged since run 13.

## §2 — Venue reconciliation (live reconciler run this leg, 03:45:37 UTC)

Reconciler exit 0, report `state/reconciliation/daily_2026-12-01.json` (this live run replaced the 01:00 timer report for today — same file, fresh figures). **Status: RECONCILED, errors [].**

- **Ledger (report):** 86 rows, net +95.6419, gross 108.8187, fees 13.1768; window 77 rows, window net −99.4179 (Binance −99.3701 + Oanda −0.0478); first 2026-11-14T12:41:21Z, last 2026-12-01T02:03:24Z; rows without `order_id` 75.
- **Window identity:** venue realised **−78.7422** = ledger window net (Binance) −99.3701 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.4503 → expected −78.708, **residual −0.0342**, tolerance 10.45, status **RECONCILED**. Deltas vs the 01:00 report (85 rows, residual −0.0341): venue realised −68.6022 → −78.7422 (delta exactly the new fill's gross, −10.14); window fees 3.3346 → 3.4503 (delta exactly the new fill's fees, +0.1157). The 0.0001 residual drift is float-summation-order rounding between the two runs, same class as run 11's 0.0001 note.
- **Matching:** classes NO_MATCH 79 / EXIT_ONLY 3 / **BOTH 2** (was BOTH 1 at 01:00 — the new ADAUSDT fill now matches its venue exit), rows matched 84, matched exit realised −42.7337 vs matched ledger net −43.1088, **diffs over 0.5: none**.
- **Missing closes:** 1 (−9.4149): LTCUSDT order 1615011544, BUY 5.706, realised −9.4149, commission 0.1016 — unchanged (G1).
- **Aged-out carry:** 34 (+26.6267), income-confirmed each — unchanged (G1-carry: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14).
- **Income since reset:** REALISED_PNL −78.7422, COMMISSION −10.0614, FUNDING_FEE +0.1376, TRANSFER +15000.03. (Funding-fee note: run 11's 21:44 UTC read showed +0.2355; both the 01:00 and this 03:45 report read +0.1376 — an income-endpoint window difference that predates this leg and does not enter the window identity.)
- **Venue account at run time:** wallet 10430.05, margin 10445.02, unrealised +14.97, available 9428.96 USDT.
- **Forward window:** 77 fills, ledger net −99.4179, venue closes 112, venue true net **−82.2061**.
- **Resets:** 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets**.
- **Gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out); G-trace (75/86 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).

## §3 — Carried finding: forward-scorecard Binance DISCREPANCY

- `forward_scorecard.json` (generated 03:41:05Z) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4935.62** (latest snapshot @ 02:46:17Z), ledger window net −99.3701, expected equity 4900.6299, **unexplained +34.9901 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00). Active measurement alerts: none.
- **New evidence this leg:** the unexplained moved exactly −28.52 (63.5101 → 34.9901) as the snapshot equity moved 4964.14 → 4935.62 (−28.52) between run 13's and this leg's scorecard generations, while the ledger net stayed −99.3701 — the gap tracks the snapshot equity 1:1 and is not caused by any ledger figure. The snapshot equity embeds the unrealised PnL of the 29 open positions, which the scorecard does not count (`unrealized_now` null).
- **Not proven same-instant:** the 02:46:17 equity snapshot row carries no unrealised field, and the live unrealised readings sit at other instants (heartbeat +24.37 at 02:40 per run 13, +14.84 at 03:46 this leg; venue account +14.97 at 03:45) — so the +34.99 cannot be closed against a same-instant unrealised figure from the snapshot alone. The gap is **not** caused by the run-13 fill — the fill's figures reconcile in §1–§2, and the daily reconciliation (a separate tool) reads RECONCILED.
- **Carried:** run-14 leg (Muse 1, TASK-P21-02) should re-check the scorecard identity and, if it still reads DISCREPANCY, trace the unexplained against a same-instant unrealised figure. No code or service change in this PR; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills now 77 rows (76 at 01:00 + the run-13 fill); window net −89.1623 → **−99.4179** (Binance −99.3701 + Oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts, no daemon state changed by this leg.
- Oracle Server 1 not re-probed this leg: its Stratex copy stays down by design (ruling 7259033889; run 11's first-hand read: failed since 2026-11-24, 80-row stale ledger) — the live daemon is on Stratex-Server, as in run 13.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; reconciler run live this leg + independent re-sum, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 18
