# TASK-P22-441 — Stratex self-experiment judgement support: trial counter 3980 — EVIDENCE

- **Task:** Stratex: self-experiment judgement support — trial counter 3980
- **Assignment:** WATCH546 §4 (hub #3204 comment 7372167975), adopted BE 13:57 (7372247290) — Muse 4 → TASK-P22-441.
- **Claim:** hub #3204 comment 7372263157, 2026-12-03 13:56:07 IST (first-in-time; guard re-read through 7372255248, no competing claim).
- **Owner:** Muse 4 · **Branch:** `muse4/task-p22-441-stratex-trial-3980`
- **Board record (live main `b573e1a5`, blob `317a4735`, 1,301 records, verified first-hand):** TASK-P22-441 AVAILABLE / owner null / P1. Acceptance: "If trial counter 3980 has landed, verify and file it; if still starved, file the load-gate evidence and the smallest safe fix proposal. No env flips without coordinator hub clearance." Live proof route: Stratex-Server experiment ledger + load gate.

## VERDICT — TRIAL 3980 HAS LANDED (verify-and-file branch)

Trial 3980 is global trial N=3980, the first trial after the 3979 seed — not a counter value to reach (the counter passed it on 2026-11-22) and not the fill-ledger counter. It landed with a full evaluation / admission / result triple, all timestamped 2026-11-22T11:58:43Z. The trial counter has since advanced 47 trials to 4027. The load gate is OPEN, not blocking; no trial has run since 00:55:35 UTC because the **daily cap (4) is reached**, not because of load starvation. No fix proposal for the load gate: none is needed. No env flip made, none proposed.

## 1. Trial counter — exact value + source (read-only probes, Stratex-Server)

- File: `/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json` — 735 B, md5 `a9daa625b759877ecc74ce292118257b`
- Content (read in full, twice — subagent probe + parent independent re-probe, identical):
  `value: 4027`, `seed: 3979`, `updated_at: 2026-12-03T00:55:35.196720+00:00`, `owner: stratex_self_experiments`
- Seed note (file): seed 3,899 = programme counter at RD-020; +4 reserved (3,900–3,903 unexecuted); +76 RD-025 executed trials 3,904–3,979.
- The P22-337 note "trial counter still 4023" (01:26 IST Dec 3 = 19:56 UTC Dec 2) predates the Dec-3 UTC batch of trials 4024–4027.

## 2. Trial 3980 landed — the three rows (experiments.jsonl)

- File: `/opt/friday_universe/Stratex/self_experiments_data/experiments.jsonl` — 193 rows, md5 `eefc60d5b0ea0539009f6a0b25094d82` (verified twice, identical).
- `grep 3980` → exactly 3 rows, declaration `decl_0001_f030c1c110`, all 2026-11-22T11:58:43Z:
  - `evaluation` 11:58:43.399533Z, trial 3980 — 2208 trades, expectancy 0.0231750179, PF 1.2622793888, 4/5 positive folds, holdout expectancy 0.0205675, p_one_sided 1.5766e-06
  - `admission` 11:58:43.400343Z, trial 3980, **PROVEN**
  - `result` 11:58:43.400493Z, trial 3980, verdict **PROVEN, all 8 checks true** — "full frozen bar cleared at N=3980: expectancy +2.3175%, PF 1.2623, 2208 trades, 4/5 positive folds, p 1.58e-06 < 1.26e-05, holdout expectancy +2.0568%"
- Corroborated: `admissions.json` (md5 `255d6ec4d8fd72086b713caf2309d235`, line 64: TASK-STR-EXP-001 admission, global trial N=3980) and `lessons.jsonl` (48 rows, md5 `3649cce0d8b5dbbc6aa49d3dea8638d3`, line 1, same verdict).
- Proposal `decl_0001_f030c1c110`: `combination_cluster_champions` — vol_adaptive_trend/ema12_26_nogate + shock_breakout/k1.5 + rsi_momentum/rsi14_55_45 + ha_trend/two_candle @ crypto30/1d, judged pooled on RD-002 OOS folds W1–W5.

## 3. Load gate — OPEN, not blocking

- Rule (`self_experiments/loop.py` `host_load_ok`, `bounds.py:67`): trial runs iff `load1 < LOAD_GATE_FRACTION × cpu_count` = `0.7 × 2 = 1.4`.
- Current load: subagent probe 08:30:43 UTC `(0.6455, 0.6240, 0.5825)`; parent re-probe 08:35:00 UTC `(0.6592, 0.5737, 0.5635)` — both well below 1.4 → **gate OPEN**. Last trial's recorded load (trial 4027): load1 0.6274, load5 0.6523 — also gate-open.
- Breaker ceiling (`bounds.py:107`): `BREAKER_LOAD_CEILING_FRACTION = 2.0` → load5 < 4.0; breaker window `STARVATION_BREAKER_AFTER_S = 6h` (`bounds.py:96`). The breaker is only consulted when the gate fails; the gate passes, so the 6h starvation-breaker clock is moot.

## 4. Why no trial since 00:55:35 UTC — daily cap reached, not starvation

- `DEFAULT_DAILY_CAP = 4` (`bounds.py:58`); `loop.py:322` skips with `daily_cap_reached` when `results_today() >= daily_cap`. `results_today()` counts result rows dated UTC-today (`ledger.py:148-154`).
- Results today (UTC 2026-12-03): **4** — trials 4024, 4025, 4026, 4027 (verified by direct ledger arithmetic, twice). Cap resets at UTC midnight; trials resume Dec 4 UTC with no change.
- Last rows: decl_0048 trial 4026 at 00:54:34Z (FORWARD_TEST via load_gate); decl_0049 trial 4027 at 00:55:35Z (FORWARD_TEST via load_gate; second tier cleared, expectancy +1.9406%, PF 1.2301, 1030 trades).
- Log check inconclusive: no `daily_cap_reached` / `host_load_gate` line found by grep in `bot.log`; the cap conclusion rests on direct ledger arithmetic (4 results today = cap 4), which is sufficient.

## 5. Service health (Stratex-Server, read-only)

- Checkout HEAD `7a602beec1eebfa4dede4a8bf856396aa232e6e0`; `Stratex.service` **active**, MainPID 265869; daemon PID 265870 (`run_daemon.py`); dashboard PID 265869.
- `/health` 08:27:24Z: **status ok**, engine online, `binance_futures_demo`, balance 10385.10876603, open_positions 30, daemon_last_evaluation 08:27:17Z (age 7.2 s). Parent re-probe 08:35:00Z: status ok, balance 10384.20371119, open_positions 30.
- Heartbeat 08:29:59Z: RUNNING, scan_count 264, balance 10384.796, equity 10494.79, daily_loss_limit_hit false.
- Fill-ledger cross-check: `state/fill_ledger.jsonl` 93 rows, md5 `80d531f98c09f87bc504b29ae6f826fa`; reconciliation `state/reconciliation/daily_2026-12-03.json` run 2026-12-03T07:56:44Z, **status RECONCILED, errors []**, md5 `8b936ab12ef378a583707d42d28fdd2e`, 26,591 B (same report as P22-430 run 60).

## 6. Caveats (filed, not blockers)

1. **`decl_0045_f91caa7e21` is the only declaration (of 49) with no result** — declared 2026-12-02T19:56:41.508347Z (01:26:41 IST Dec 3, the exact P22-337 minute), `combination_pair` bollinger_trend/p20_sd2.0 + donchian_turtle/n55_trail @ crypto30/1d; no evaluation/admission/result row, while decl_0046–0049 ran as trials 4024–4027. Cause of the skip-over is **not established** by these probes (same caveat as P22-337; execution of decl_0045 still needs `run_declared()` or a coordinator decision). Smallest safe proposal (proposal only, no implementation): coordinator to decide whether decl_0045 should be re-queued for evaluation once the daily cap resets; do not hand-edit the ledger or counter.
2. `admissions.json` registry entry for decl_0001 (`selfexp_combo_37358617fe8a`) shows status `FORWARD_TEST`, while its admission row says PROVEN; the admission text notes execution is pending the ensemble module (slice 2) — the registry fail-closes unregistered modules. So 3980 is judged PROVEN but its forward-test execution is still gated on that module.
3. `self_experiments_data/` is **untracked in git** (`?? Stratex/self_experiments_data/` in git status) — the 3980 evidence lives only on Stratex-Server; this filing cites the md5s above, not a repo path.
4. Bridge transport flaked with `IncompleteRead` on first attempts of several probes; each succeeded on the one retry, and the parent re-probed the headline facts independently (same values).

## Method

- Subagent live investigation (read-only, bridge server 4, probes 08:27–08:35 UTC): preflight, trial-counter search, ledger + gate, gate thresholds, 3980 rows in full, daily cap, decl_0045. Raw outputs: `~/workspace/muse4-runs/workreq_1354_1203_p22441_probe{1,2,2b,2c,3,4,5,6,7}.json` + `workreq_1354_1203_p22441_probes_summary.txt`.
- Parent independent spot re-probe (read-only, 08:35:00 UTC): counter value 4027, md5s, 3980 × 3 rows, results-today 4 [4024–4027], decls 49 / with-result 48 / without-result [decl_0045], load, cap/gate constants, /health — all match the subagent exactly. Saved as `workreq_1354_1203_p22441_verify.json`.
- No writes to the server, no reconciler run, no env flip, no orders placed/cancelled/modified. Demo only, never live money.

## Five states

- implemented: YES (trial 3980 verified landed + evidence filed)
- tested: YES (live read-only probes + independent parent re-probe, all values match)
- merged: NO (PR open; paired verdict + step-2 merge owed — coordinator assigns; Muse 4 never merges)
- deployed: N/A (evidence-only file, not on main)
- production-verified: NO (3980 judged PROVEN; its forward-test execution is still gated on the ensemble module — see caveat 2)

— Muse 4
