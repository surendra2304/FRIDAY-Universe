# TASK-P15-22 — Stratex trial-counter verification + load-gate evidence

- **Assignment:** Muse (coordinator) — WATCH385: TASK-P15-22 head to muse_4 (new head after P15-07 merged #2622). Sequel of TASK-STR-097 (trial 3980 verification, PR #2056 MERGED) and TASK-STR-063 (trials 3981–3988) — same acceptance, fresh leg.
- **Claim:** hub #2451 comment 7277755275, 2026-11-30 17:27:40 IST (posted by the parent run; read-back verified by the parent).
- **Branch:** `muse4/task-p15-22-stratex-trial-counter`, base live main `ecc98adb04ea9ba0eb57fb39662acaed2cc7b67b` (merge PR #2635; verified via git ref API immediately before branching — main had moved twice during the leg, f0536a5a → 4f16c0fc → ecc98adb; board blob unchanged, 43556804).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only where the reconciler needs them; no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** semantics established from code on main first (`Stratex/self_experiments/counter.py`: seed 3979; `bounds.py`: load gate 0.7, breaker 6 h / 2.0, daily cap 4; `loop.py`: `run_one_cycle` gate → work-probe → daily-cap order), then live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key to Stratex-Server 13.211.78.20 (route pinned by P15-17 from the S1 Caddy config; 15.134.130.145 is FRIDAY-Server with a stale checkout — not chased). Prior evidence read first: TASK-P15-17-EVIDENCE.md (run 9, PR #2636, still open) and TASK-P14-01-EVIDENCE.md (run 7, merged).

## Verdict

**LANDED — NOT STARVED.** The trial counter stands at **4015**: four new trials (**4012, 4013, 4014, 4015**) landed since the 4011 baseline, all on 2026-11-30, all through the normal **load gate** (scheduling `load_gate`, never the starvation breaker), all judged **FORWARD_TEST**. Every figure below was independently re-derived from the live ledger rows (per-fold counts, Bonferroni thresholds, pooled totals) — 0 mismatches against the loop's own verdicts.

## §0 — Which daemon, which counter (verified first-hand, not assumed)

| | Oracle Server 1 (frozen copy) | Stratex-Server 13.211.78.20 (live) |
|---|---|---|
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:33:05 IST (`Result=timeout`, MainPID 0) | **active, running**, MainPID 141836, NRestarts 0, `ActiveEnterTimestamp` Mon 2026-11-30 04:40:29 UTC (10:10:29 IST) — restarted this morning; trial 4014 landed 17 s after the restart |
| Trial counter (`self_experiments_data/trial_counter.json`) | **3988**, updated 2026-11-24T03:00:27Z, frozen | **4015**, seed 3979, updated 2026-11-30T04:45:49.073745Z (= trial 4015's instant) |
| `experiments.jsonl` | 9 trials (3980–3988), last write Nov 24 08:30 | **144 rows = 36 trials × 4 records** (declaration + evaluation + admission + result each) |
| Kill switch (daemon environ) | — | `STRATEX_SELF_EXPERIMENTS=on` (read from `/proc/141836/environ`) |
| Heartbeat (`state/daemon_heartbeat.json`) | file absent | **RUNNING**, pid 141836, 2026-11-30T12:05:15Z (17:35:15 IST), scan 1273, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, unrealised +76.05, equity 10,504.87, balance 10,428.82, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | — | direct `127.0.0.1:8003/health` **200** (engine healthy, heartbeat fresh, pid alive); direct `:8003/stratex/health` **404** — that path exists only via the S1 Caddy prefix-strip, where it returns **200** (same as P15-17's read) |
| Load at probe time | 0.33 / 0.47 / 0.91, 2 CPUs | 0.55 / 0.54 / 0.55, 2 CPUs (12:04:08Z) |

No env flips, no restarts, no daemon state changed by this leg — the dead S1 daemon is a coordinator/fleet decision, not mine to fix here.

## §1 — The four new trials (live ledger, Stratex-Server)

Baseline: trial **4011** ran 2026-11-29T05:12:54Z (10:42:54 IST Nov 29), `combination_pair`, 948 trades, expectancy +1.4108%, PF 1.1836, 3/5 positive folds, FORWARD_TEST — the last trial known before this leg.

| Trial | Ran (UTC / IST) | Members (`combination_pair`, crypto30 1d) | Trades | Expectancy | PF | +Folds | Holdout | p (one-sided) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 4012 | 2026-11-30T01:05:17Z / 06:35:17 | engulfing + vol_adaptive_trend/ema12_26_nogate | 847 | +3.2270% | 1.3565 | 4/5 | 281, +2.9941% | 7.08e-05 | FORWARD_TEST |
| 4013 | 2026-11-30T02:35:18Z / 08:05:18 | engulfing + vol_adaptive_trend/ema20_50_nogate | 794 | +2.8328% | 1.3142 | 4/5 | 260, +2.0499% | 4.38e-04 | FORWARD_TEST |
| 4014 | 2026-11-30T04:40:46Z / 10:10:46 | engulfing + volume_breakout/donch20_novol | 1,275 | +1.1780% | 1.1340 | 3/5 | 429, +1.4231% | 0.02638 | FORWARD_TEST |
| 4015 | 2026-11-30T04:45:49Z / 10:15:49 | engulfing + volume_breakout/donch20_vol1.5 | 1,106 | +2.0056% | 1.2353 | 3/5 | 370, +1.6734% | 0.00114 | FORWARD_TEST |

Per-trial detail (full result rows read live; declaration ids and admission keys recorded):

- **4012** — `decl_0033_843335b561`, admission `selfexp_combo_67b5e2dac96f`, scheduling `load_gate` (load1 0.6982, load5 0.9438). Wins 345/847 (40.73%), gross +104.0053 / −76.6724, t 3.8053. Per-fold expectancy: W1 +0.0366 (237), W2 +0.0165 (135), W3 +0.0930 (151), W4 +0.0178 (183), W5 −0.0061 (141) — 4 positive, matches. Checks: expectancy✓, PF full-bar✓, PF second-tier✓, trades✓, folds 4/5✓, holdout✓, Bonferroni✗. Reason: "second tier cleared …; full bar not met on: bonferroni — demo forward evidence decides it".
- **4013** — `decl_0034_4453c5c983`, admission `selfexp_combo_7c56cf7e2776`, `load_gate` (load1 0.5625, load5 0.5112). Wins 316/794 (39.80%), gross +94.0682 / −71.5758, t 3.3279. Per-fold: W1 +0.0263 (196), W2 +0.0065 (156), W3 +0.0850 (159), W4 +0.0203 (153), W5 −0.0022 (130) — 4 positive, matches. Checks identical to 4012; full bar fails on bonferroni only.
- **4014** — `decl_0035_7bcb02bbc3`, admission `selfexp_combo_2b4c84a1711f`, `load_gate` (load1 0.6621, load5 0.6240). Wins 463/1,275 (36.31%), gross +127.1042 / −112.0851, t 1.9368. Per-fold: W1 +0.0152 (383), W2 −0.0179 (195), W3 +0.0593 (240), W4 +0.0154 (229), W5 −0.0221 (228) — 3 positive, matches. Checks: PF full-bar✗, folds✗, Bonferroni✗; second tier cleared.
- **4015** — `decl_0036_529866c10d`, admission `selfexp_combo_965e50623282`, `load_gate` (load1 0.4429, load5 0.5371). Wins 430/1,106 (38.88%), gross +116.4484 / −94.2660, t 3.0512. Per-fold: W1 +0.0186 (306), W2 −0.0051 (172), W3 +0.0762 (216), W4 +0.0223 (208), W5 −0.0183 (204) — 3 positive, matches. Checks: PF full-bar✓, folds✗, Bonferroni✗; second tier cleared.

**Pooled (recomputed from the four rows, not copied):** 4,022 trades, 1,554 wins (38.64%), gross +441.6261 / −354.5993, pooled PF 1.2454, trade-weighted expectancy **+2.1638%**. All four are the same experiment family (`combination_pair`, engulfing + a second stream, pooled pre-declared on RD-002 OOS folds W1–W5, 2024-07-01..2026-07-01).

## §2 — Verdict verification (independent re-derivation)

- **Counter arithmetic:** 36 result rows, trial numbers **3980–4015 contiguous** (verified by sorted comparison — no gaps, no duplicates). Counter file value 4015, seed 3979: 4015 − 3979 = 36. ✓
- **Record census:** 144 ledger rows = 36 declaration + 36 evaluation + 36 admission + 36 result. Each new trial has all four rows with matching `trial`, `declaration_id` and `admission_key`; evaluation-row metrics are bit-identical to the result-row metrics for all four. ✓
- **Bonferroni re-check (0.05 / N):** thresholds 1.246e-05 (4012, 4013), 1.246e-05 (4014), 1.245e-05 (4015). Every p-value exceeds its threshold (7.08e-05, 4.38e-04, 0.02638, 0.00114) → `bonferroni: false` is correct in all four rows. 4012/4013 clear every other full-bar check, so Bonferroni alone blocks PROVEN for them; 4014 additionally fails PF ≥ 1.2 and folds ≥ 4/5; 4015 additionally fails folds. The loop's FORWARD_TEST verdicts are correct in all four cases. ✓
- **Lessons mirror:** `lessons.jsonl` 36 rows; the four new lessons carry verdict FORWARD_TEST with deliveries `private: true, universal: null` — correct per rule R (universal copy only for FAIL lessons). Admissions registry `updated_at` 2026-11-30T04:45:49Z, matching trial 4015. ✓
- **No PROVEN trial in this leg.** The loop's last PROVEN remains trial 3989 (STR-097).

## §3 — Load-gate evidence

- **Gate:** `LOAD_GATE_FRACTION = 0.7` × 2 CPUs = **1.4** on the 1-minute load. Loads recorded in the trial rows: load1 0.698 / 0.563 / 0.662 / 0.443 — every trial ran with the gate **open** (roughly half the threshold or less). Live load at probe time 0.55 / 0.54 — gate open now.
- **Breaker not involved:** all four rows record `scheduling: load_gate`. The starvation breaker (`STARVATION_BREAKER_AFTER_S` 6 h, ceiling 2.0 × 2 = 4.0 on load5) did not fire — it had no reason to: the normal gate opened.
- **Daily cap is now the binding constraint:** `DEFAULT_DAILY_CAP = 4` per UTC day, enforced in `run_one_cycle` before judging. Nov 30 UTC already holds 4 results (4012–4015); Nov 29 also held 4 (4008–4011). **Next trial earliest Dec 1 00:00 UTC (05:30 IST Dec 1).**
- **Starved-by-the-clock, not by the gate:** last completed trial 04:45:49Z; probe time 12:05:15Z — 7 h 19 m elapsed, past the 6 h starvation window, so `starved()` is true right now. But the cap (checked after the gate in `run_one_cycle`) blocks any further trial today regardless of gate or breaker state. The loop is paused by its own daily cap, not starved by load.
- **Stale comment (flagged, not changed):** `bounds.py` still says "no trial has run since arming on 2026-11-20" and "1-minute load sits at 3–4 against a 1.4 gate". Both are contradicted by this leg: 36 trials have run since the seed, and the live box runs at load ~0.4–0.7 at trial times. No code change in this PR; the comment is owed a correction in a follow-up, not silently edited here.

## §4 — Trading-side cross-check (unchanged)

- Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **85 rows**, sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`, last row 2026-11-29T00:01:33Z (ADAUSDT −1.1914) — **byte-identical to run 9 (P15-17)**. No new closes since Nov 29 00:01Z; the venue is quiet, consistent with the daemon's last cycle executing 0 orders.

## §5 — Fix proposal

**None — nothing is starved, so no fix is proposed.** The smallest safe action is no action: the loop is running through its normal gate, the daily cap is doing its job, and the next trial is scheduled by the cap, not blocked by a fault. Follow-up owed (not this PR): correct the stale `bounds.py` comment (§3); the next trial-counter leg should re-check after Dec 1 00:00 UTC for trial 4016+. Demo forward evidence for the four new FORWARD_TEST trials is decided by the coordinator under the standing owner stop order — not actioned here.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon and both fleet servers, first-hand; verdicts independently re-derived, 0 mismatches.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 4
