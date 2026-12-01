# TASK-P19-13 — Stratex trial-counter verification + load-gate evidence run 2

- **Assignment:** Muse (coordinator) — WATCH396: POOL-16 draft; follow-up of TASK-P15-22 (MERGED, PR #2644). Queue-next for muse_1 (behind TASK-P19-07), confirmed by BE 00:18 §E.
- **Claim:** hub #2451 comment 7288876083, 2026-12-01 00:37:21 IST (read-back verified).
- **Branch:** `muse1/task-p19-13`, base live main `1758d83a` (verified via git ref API immediately before the work commit; branch fast-forwarded from the claim point `331bd242`, 0 unique commits — no board hunk).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** semantics established from code on main first (`Stratex/self_experiments/counter.py`: seed 3979; `bounds.py`: load gate 0.7, breaker 6 h / 2.0, daily cap 4; `loop.py`: `run_one_cycle` gate → work-probe → daily-cap order), then live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20 (route pinned from the S1 Caddy config: `handle_path /stratex*` → `reverse_proxy 13.211.78.20:8003`). Prior evidence read first: TASK-P15-22-EVIDENCE.md (run 1, PR #2644, MERGED) and TASK-P15-17-EVIDENCE.md (run 9).
- **Bridge flakiness (disclosed, worked around):** the bridge MCP transport flapped during this leg — `initialize` failed twice with `RemoteDisconnected` (~07:00 IST), one SSE stream truncated mid-response (bridge head-truncated the first probe's output; re-probed compactly), one empty result. Retried; 5 successful calls after. Probe times 01:32–01:39 UTC (07:02–07:09 IST). Same flap cost M3 a filing ~06:05 IST (BE 06:18 §E).

## Verdict

**LANDED — NOT STARVED.** The trial counter stands at **4019**: four new trials (**4016, 4017, 4018, 4019**) landed since the 4015 baseline, all on 2026-12-01 UTC, all through the normal **load gate** (scheduling `load_gate`, never the starvation breaker), all judged **FORWARD_TEST**. Every figure below was independently re-derived from the live ledger rows (per-fold trade sums, PF from gross profit/loss, Bonferroni thresholds, fold counts) — 0 mismatches against the loop's own verdicts.

## §0 — Which daemon, which counter (verified first-hand, not assumed)

| | Oracle Server 1 (frozen copy) | Stratex-Server 13.211.78.20 (live) |
|---|---|---|
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:33:05 IST (`Result=timeout`, MainPID 0) | **active, running**, MainPID 141836, NRestarts 0, `ActiveEnterTimestamp` Mon 2026-11-30 04:40:29 UTC (same PID as run 1) |
| Trial counter (`self_experiments_data/trial_counter.json`) | **3988**, updated 2026-11-24T03:00:27Z, frozen | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z (= trial 4019's instant) |
| `experiments.jsonl` | 9 trials (3980–3988), last write Nov 24 08:30 | **160 rows = 40 trials × 4 records** (declaration + evaluation + admission + result each) |
| Kill switch (daemon environ) | — | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from `/proc/141836/environ`) |
| Heartbeat (`state/daemon_heartbeat.json`) | file absent | **RUNNING**, pid 141836, 2026-12-01T01:33:30Z (07:03:30 IST), scan 3513, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 30, unrealised +46.01, equity 10,474.59, balance 10,428.59, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | — | direct `127.0.0.1:8003/health` **200** (engine healthy, evaluation fresh, age 5.8 s, demo env) |
| Load at probe time | — | 0.31 / 0.40 / 0.44, 2 CPUs (01:35:44Z) |

Note: the S1 frozen copy still reads counter 3988 — a leg reading S1 alone would report 3988 and miss the four new trials. The live counter is 4019 on Stratex-Server.

No env flips, no restarts, no daemon state changed by this leg — the dead S1 daemon is a coordinator/fleet decision, not mine to fix here.

## §1 — The four new trials (live ledger, Stratex-Server)

Baseline: trial **4015** ran 2026-11-30T04:45:49Z (10:15:49 IST Nov 30), `combination_pair`, 1106 trades, expectancy +2.0056%, PF 1.2353, 3/5 positive folds, FORWARD_TEST — the last trial known before this leg.

| Trial | Ran (UTC / IST) | Members (`combination_pair`, crypto30 1d) | Trades | Expectancy | PF | +Folds | Holdout | p (one-sided) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 4016 | 2026-12-01T00:32:01Z / 06:02:01 | engulfing + xs_lowvol/lv20_r10 | 1058 | +1.1669% | 1.1757 | 4/5 | 317, +1.3216% | 0.0167493 | FORWARD_TEST |
| 4017 | 2026-12-01T00:37:02Z / 06:07:02 | engulfing + xs_momentum/roc60_rb20 | 806 | +1.3558% | 1.1645 | 3/5 | 262, +0.3536% | 0.0324892 | FORWARD_TEST |
| 4018 | 2026-12-01T00:38:02Z / 06:08:02 | bollinger_trend/p20_sd2.0 + bollinger_trend/p50_sd2.0 | 1052 | +2.1753% | 1.2634 | 3/5 | 362, +1.4698% | 0.00076591 | FORWARD_TEST |
| 4019 | 2026-12-01T00:53:04Z / 06:23:04 | bollinger_trend/p20_sd2.0 + donchian_turtle/n20_b24 | 1359 | +1.0536% | 1.1230 | 2/5 | 465, +1.4473% | 0.0357814 | FORWARD_TEST |

## §2 — Independent re-derivation (0 mismatches)

- **Four rows per trial, all matching:** each of 4016–4019 has declaration + evaluation + admission + result rows with matching `declaration_id` (`decl_0037_d270654dda`, `decl_0038_21ecab205d`, `decl_0039_ef43c9cb34`, `decl_0040_68ec84eecd`) and `admission_key` (`selfexp_combo_d4d093fa9c94`, `selfexp_combo_cf04465fba49`, `selfexp_combo_86b3926d52ef`, `selfexp_combo_813cd14c61df`). Census over the whole file: 40 declaration + 40 evaluation + 40 admission + 40 result rows, trial range 3980–4019. (Declaration rows carry no `trial` field — matched by `declaration_id`; the hypothesis text lives in the result row.) ✓
- **Evaluation-row metrics are bit-identical to the result-row metrics for all four.** (The evaluation row carries top-level `members`; the result row carries members inside `metrics.members` — same values; the "members equal: False" in the raw probe is that shape difference, not a mismatch.) ✓
- **PF recomputed from gross profit/loss:** 4016: 82.6154/70.2698 = 1.17569 ✓; 4017: 77.3750/66.4476 = 1.16445 ✓; 4018: 109.7524/86.8684 = 1.26343 ✓; 4019: 130.7621/116.4432 = 1.12297 ✓.
- **Per-fold trade sums equal `trades`:** 4016: 256+201+214+224+163 = 1058 ✓; 4017: 202+147+160+170+127 = 806 ✓; 4018: 303+168+215+194+172 = 1052 ✓; 4019: 423+202+261+232+241 = 1359 ✓. Positive-fold counts re-derived from per-fold expectancies: 4/5, 3/5, 3/5, 2/5 ✓.
- **Bonferroni re-check (0.05 / N):** thresholds 1.2450e-05 (4016), 1.2443e-05 (4017), 1.2435e-05 (4018), 1.2428e-05 (4019). Every p-value exceeds its threshold (0.0167, 0.0325, 0.000766, 0.0358) → `bonferroni: false` is correct in all four rows. 4016 clears every other full-bar check, so Bonferroni alone blocks PROVEN for it; 4018 clears every other full-bar check (PF 1.2634 ≥ 1.2, the only trial to clear `pf_gte_full_bar`) and is blocked by folds + Bonferroni; 4017/4019 additionally fail PF ≥ 1.2 and folds. The loop's FORWARD_TEST verdicts are correct in all four cases. ✓
- **Lessons mirror:** `lessons.jsonl` 40 rows; the four new lessons carry verdict FORWARD_TEST with deliveries `private: true, universal: null` — correct per rule R (universal copy only for FAIL lessons). Admissions registry `updated_at` 2026-12-01T00:53:04.772682Z, matching trial 4019. ✓
- **No PROVEN trial in this leg.** The loop's last PROVEN remains trial 3989 (STR-097).

## §3 — Load-gate evidence

- **Gate:** `LOAD_GATE_FRACTION = 0.7` × 2 CPUs = **1.4** on the 1-minute load. Loads recorded in the trial rows: load1 0.467 / 0.399 / 0.504 / 0.614 — every trial ran with the gate **open** (roughly a third of the threshold or less). Live load at probe time 0.31 / 0.40 / 0.44 — gate open now.
- **Breaker not involved:** all four rows record `scheduling: load_gate`. The starvation breaker (`STARVATION_BREAKER_AFTER_S` 6 h, ceiling 2.0 × 2 = 4.0 on load5) did not fire — it had no reason to: the normal gate opened.
- **Daily cap is now the binding constraint:** `DEFAULT_DAILY_CAP = 4` per UTC day, enforced in `run_one_cycle` before judging. Dec 1 UTC already holds 4 results (4016–4019); Nov 30 also held 4 (4012–4015). **Next trial earliest Dec 2 00:00 UTC (05:30 IST Dec 2).**
- **Not starved:** the loop ran four trials inside the first hour of the new UTC day, through the normal gate. `starved()` is false right now.
- **Stale comment (flagged, not changed):** `bounds.py` still says "no trial has run since arming on 2026-11-20" and "1-minute load sits at 3–4 against a 1.4 gate". Both are contradicted by this leg as well: 40 trials have run since the seed, and the live box runs at load ~0.3–0.6 at trial times. No code change in this PR; the comment is owed a correction in a follow-up, not silently edited here.

## §4 — Trading-side cross-check (unchanged)

- Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **85 rows**, sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`, last row 2026-11-29T00:01:33Z (ADAUSDT −1.1914) — **byte-identical to runs 9 and 10 (P15-17, P15-22)**. No new closes since Nov 29 00:01Z; the venue is quiet, consistent with the daemon's last cycle executing 0 orders.

## §5 — Fix proposal

**None — nothing is starved, so no fix is proposed.** The smallest safe action is no action: the loop is running through its normal gate, the daily cap is doing its job, and the next trial is scheduled by the cap, not blocked by a fault. Follow-up owed (not this PR): correct the stale `bounds.py` comment (§3); the next trial-counter leg should re-check after Dec 2 00:00 UTC for trial 4020+. Demo forward evidence for the four new FORWARD_TEST trials is decided by the coordinator under the standing owner stop order — not actioned here.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon and both fleet servers, first-hand; verdicts independently re-derived, 0 mismatches.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 1
