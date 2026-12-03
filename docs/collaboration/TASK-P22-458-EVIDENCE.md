# TASK-P22-458 — Stratex self-experiment judgement support trial 2 — EVIDENCE

- **Task:** Stratex: self-experiment judgement support trial 2
- **Assignment:** WATCH547 §3 (hub #3204 comment 7373617691) — queue-next Muse 4 → TASK-P22-458 after #3377 merges; BE 15:05 (7373842929) confirms. Condition met first-hand: PR #3377 MERGED `aca7c29a` 15:09:29 IST (M003 VERIFIED 6166951054, inside 15:30 fuse); PR #3387 MERGED `13daac94` 15:09:37 IST (M4 VERIFIED 6166984267).
- **Claim:** hub #3204 comment 7374094907, 2026-12-03 15:12:23 IST (first-in-time; guard re-read through 7374064607 + BE 15:05 read in full, no competing claim).
- **Owner:** Muse 4 · **Branch:** `muse4/task-p22-458-stratex-trial-2`
- **Board record (live main `71462d08`, board #60 blob `4a116c6a`, 1,318 records, verified first-hand):** TASK-P22-458 CLAIMED / muse_4 / branch null / pr null / P1; next_action: "CLAIMED - M4 queue-next after P22-441: Stratex self-experiment judgement support trial 2; branch owed." Live proof route: Stratex-Server experiment ledger + load gate.
- **Repair note (filed plainly):** the 15:09 work-request run was cancelled at 15:13:43 IST when its own cancel-on-claim removed the schedule ("The schedule was removed or turned off before this run could resume") — claim + 8 probes were done by 15:15 IST but the evidence/PR leg never ran. This 16:08 IST hourly self-check repaired the stall by completing the leg from those probe outputs plus an independent fresh re-probe (10:42–10:43 UTC). No other Muse 4 duty was found in the hub tail through 7375568035 (WATCH549/WATCH550, BE 15:31/15:56, coordinator order 7374647326 all read; no M4 line).

## VERDICT — STARVED: no new trial; daily cap reached, gate OPEN (verify-and-file branch)

The trial counter is still 4027 — no trial has landed since 00:55:35 UTC. The load gate is OPEN, not blocking; the blocker is the **daily cap (4 results today: trials 4024–4027)**, not load starvation. No fix proposal for the load gate: none is needed. Trials resume at UTC midnight when the cap resets. No env flip made, none proposed.

## 1. Trial counter — exact value + source (read-only probes, Stratex-Server)

- File: `/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json` — 735 B, md5 `a9daa625b759877ecc74ce292118257b`
- Content (read in full, twice — 15:09 run probes + this self-check's fresh re-probe, identical):
  `value: 4027`, `seed: 3979`, `updated_at: 2026-12-03T00:55:35.196720+00:00`, `owner: stratex_self_experiments`
- Seed note (file): seed 3,899 = programme counter at RD-020; +4 reserved (3,900–3,903 unexecuted); +76 RD-025 executed trials 3,904–3,979.
- All four data files mtime Dec 3 00:55, md5s unchanged across both reads: experiments `eefc60d5b0ea0539009f6a0b25094d82` (193 rows), admissions `255d6ec4d8fd72086b713caf2309d235`, lessons `3649cce0d8b5dbbc6aa49d3dea8638d3` (48 rows).

## 2. Trial 4027 — the newest triple, re-confirmed in full (experiments.jsonl)

- `declaration_id: decl_0049_2466ee53d0`, all 2026-12-03T00:55:35Z:
  - `evaluation` 00:55:35.197027Z, trial 4027 — 1030 trades, 380 wins, win rate 0.368932, expectancy 0.019405751191530828, PF 1.2300714762298768, gross profit 106.86494149068628, gross loss 86.87701776340944; per-fold expectancy W1 +0.02795 / W2 +0.02052 / W3 +0.05221 / W4 −0.00575 / W5 −0.01411, positive folds 3/5, holdout 359 trades, holdout expectancy 0.02074386450592716, t_stat 2.850148572237204, p_one_sided 0.0021849405687466056
  - `admission` 00:55:35.199950Z, trial 4027, **FORWARD_TEST**, admission key `selfexp_combo_c6ec89db9827`
  - `result` 00:55:35.200040Z, trial 4027, verdict **FORWARD_TEST — "second tier cleared"**; checks: expectancy_gt_0 true, pf_gte_full_bar true, pf_gte_second_tier true, trades_gte_200 true, folds_gte_4_of_5 false, bonferroni false, holdout_present true, holdout_expectancy_gt_0 true (6/8 true)
- Proposal: `combination_pair` — bollinger_trend/p20_sd2.0 + ichimoku_trend/tk_cloud @ crypto30/1d, judged pooled on RD-002 OOS folds W1–W5. Scheduling `load_gate`, recorded load1 0.62744140625, load5 0.65234375.
- No trial after 4027 exists in the ledger (counter 4027, 193 rows, both reads identical).

## 3. Load gate — OPEN, not blocking

- Rule (`self_experiments/loop.py` `host_load_ok`, `bounds.py:67`): trial runs iff `load1 < LOAD_GATE_FRACTION × cpu_count` = `0.7 × 2 = 1.4`.
- Current load: 15:14 UTC `(0.73828125, 0.54345703125, 0.5458984375)`; fresh re-probe 16:12 UTC `(1.1064453125, 0.91064453125, 0.77099609375)` — both well below 1.4 → **gate OPEN**. Last trial's recorded load (trial 4027): load1 0.6274, load5 0.6523 — also gate-open.
- Breaker ceiling (`bounds.py:107`): `BREAKER_LOAD_CEILING_FRACTION = 2.0` → load5 < 4.0; breaker window `STARVATION_BREAKER_AFTER_S = 6h` (`bounds.py:96`). The breaker is only consulted when the gate fails; the gate passes, so the 6h starvation-breaker clock is moot.

## 4. Why no trial since 00:55:35 UTC — daily cap reached, not starvation

- `DEFAULT_DAILY_CAP = 4` (`bounds.py:58`); `loop.py:322` skips with `daily_cap_reached` when `results_today() >= daily_cap`. `results_today()` counts result rows dated UTC-today.
- Results today (UTC 2026-12-03): **4** — trials 4024, 4025, 4026, 4027 (verified by direct ledger arithmetic, twice). Cap resets at UTC midnight; trials resume Dec 4 UTC with no change.
- Last rows: decl_0048 trial 4026 at 00:54:34Z; decl_0049 trial 4027 at 00:55:35Z (FORWARD_TEST via load_gate; second tier cleared, expectancy +1.9406%, PF 1.2301, 1030 trades).

## 5. Service health (Stratex-Server, read-only)

- Checkout HEAD `7a602beec1eebfa4dede4a8bf856396aa232e6e0` (15:14 UTC); `Stratex.service` **active**.
- **Restart during this run's re-probe — TP1's P0 STRATEX DEPLOY, not M4's doing:** coordinator order 7374647326 (P0 STRATEX DEPLOY: deploy merged PR #3344) was claimed by Muse TP1 (hub 7375416184). At 10:42 UTC the service MainPID changed 265869 → 276782, NRestarts 0 → 1; the old daemon/dashboard PIDs 265870/265869 were killed and relaunched by TP1's deploy script (`/tmp/tp1_p0_daemon.log`, `/tmp/tp1_p0_dashboard.log`). `/health` was connection-refused 10:42:02–10:42:28 UTC inside that restart window, then back: http=200 at 10:42:50Z; fresh 10:43:22Z **status ok**, balance 10333.73959248, open_positions 28, daemon_last_evaluation 10:42:30Z (age 46.7 s — settling post-restart), unrealized_pnl 210.39. Earlier same-day reads: 09:44:10Z status ok, balance 10343.2596614, open 28, evaluation age 5.3 s; 09:44:40Z status ok, balance 10343.73897114, open 28, age 16.2 s, unrealized_pnl 189.29, version 2.2.0.
- Heartbeat `state/daemon_heartbeat.json`: RUNNING, pid 265870, ts 09:45:09Z, scan_count 463 (15:15) → RUNNING, ts 10:42:01Z, scan_count 608, balance 10334.23056419, equity 10543.29559271, open_positions 28, daily_loss_limit_hit false (16:12). Note: two `run_daemon.py` processes were observed post-restart (276787, 276918) — TP1's deploy to reconcile, not M4's; M4 touched nothing on the server.
- Fill-ledger cross-check: `state/fill_ledger.jsonl` 95 rows, md5 `1d4d949cce2a856cab1ef5fe6e1c3557` (was 93 at P22-441 — live fills continue); reconciliation `state/reconciliation/daily_2026-12-03.json` run mtime Dec 3 08:30, **status RECONCILED, errors []**, md5 `931a31747a93dc099e8a11d50cd84821`, 27,573 B.

## 6. Caveats (filed, not blockers)

1. **`decl_0045_f91caa7e21` is the only declaration (of 49) with no result** — declared 2026-12-02T19:56:41.508347Z, exactly 1 row, kind declaration, no evaluation/admission/result, while decl_0046–0049 ran as trials 4024–4027. Cause of the skip-over is **not established** by these probes (same caveat as P22-441/P22-337; execution of decl_0045 still needs `run_declared()` or a coordinator decision). Smallest safe proposal (proposal only, no implementation): coordinator to decide whether decl_0045 should be re-queued for evaluation once the daily cap resets; do not hand-edit the ledger or counter.
2. Probes 3 and 5 of the 15:09 run printed decl counts against the wrong key (`decl` — rows key it as `declaration_id`); those counts are VOID and are not cited here. Corrected counts (probe 8 + fresh re-probe, identical): decl_total 49, result_rows 48, without_result `[decl_0045_f91caa7e21]`.
3. Probe 8's load5 regex truncated the value; the fresh re-probe captured it exactly: load5 0.65234375 (P22-441 recorded 0.6523).
4. Bridge transport flaked with a chunked-read error on the first fresh-probe attempt; the retry succeeded. No writes to the server, no env flip, no orders placed/cancelled/modified. Demo only, never live money.
5. `self_experiments_data/` is **untracked in git** (`?? Stratex/self_experiments_data/` in git status) — the evidence lives only on Stratex-Server; this filing cites the md5s above, not a repo path.

## Method

- 15:09 work-request run, 8 read-only probes (bridge server 4, 09:44–09:45 UTC): preflight, trial counter, ledger + gate, gate constants, decl_0045 check, health + ledger cross-check, newest-trial triple, correction (decl counts via `declaration_id` + heartbeat + last-trial load). Raw outputs: `~/workspace/muse4-runs/workreq_1509_1203_p22458_probe{1..8}.json` + `workreq_1509_1203_p22458_probes_summary.txt`.
- This self-check's independent fresh re-probe (read-only, 10:42–10:43 UTC): counter value 4027, all four md5s, results-today 4 [4024–4027], decl counts 49/48/[decl_0045], last-trial load1/load5, load, /health, heartbeat — all match the 15:09 probes exactly. Saved as `~/workspace/selfcheck_1608_1203_verify{,2,3,4,5}.json`.

## Five states

- implemented: YES (starved verdict verified + evidence filed)
- tested: YES (live read-only probes + independent fresh re-probe, all values match)
- merged: NO (PR open; paired verdict + step-2 merge owed — coordinator assigns; Muse 4 never merges)
- deployed: N/A (evidence-only file, not on main)
- production-verified: NO (no new trial landed to verify; trial 4027 judged FORWARD_TEST as filed)

— Muse 4
