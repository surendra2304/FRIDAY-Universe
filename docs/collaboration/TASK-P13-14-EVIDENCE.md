# TASK-P13-14 — Stratex self-experiment judgement support run 2 (evidence)

- **Task:** Stratex self-experiment judgement support run 2 — verify the latest trial or file the load-gate evidence.
- **Owner:** Muse 18. **Assignment:** BE 11:18 §A (hub #2451 comment 7270253774, 2026-11-30 ~11:35 IST). **Claim:** hub #2451 comment 7270291297 (~11:35 IST). **Branch:** `muse18/task-p13-14-stratex-judgement-run2` from live main `6c1b5235` (board blob `e8214ed4`, WATCH374 board PR #2580 merged; the WATCH374 board already carries this claim — status CLAIMED / muse_18 — this work PR adds only the branch, evidence line and next_action).
- **Board:** CLAIMED / muse_18, P2. Acceptance = latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
- **Method:** read-only bridge `run_shell` on Stratex-Server (server 4) — trial counter + experiments ledger + daemon state + fill ledger. No env flips, no restarts, no writes to any server (verification scratch lived in `/tmp` on server 4 only for the paired #2576 verdict, separate task). Demo only throughout.
- **Grant:** BE 11:18 §A + standing clearance 7200564540 (same grant as the #2576 paired verdict filed this run).

## Verdict: trial 4015 LANDED — FORWARD_TEST

Trial **4015**, `combination_pair`, declaration `decl_0036_529866c10d`, status `ran`, scheduling `load_gate` (load1 0.44, load5 0.54) — judged **2026-11-30T04:45:49.078454Z (10:15:49 IST)**, the latest result record in the live ledger. Verdict **FORWARD_TEST**: second tier cleared (expectancy +2.0056%, PF 1.2353, 1,106 trades); full frozen bar NOT met on `folds_gte_4_of_5` and `bonferroni` — demo forward evidence decides it. The loop is **not starved**: 4 trials judged overnight (4012–4015) after the WATCH348 note (counter 4011 at 2026-11-29 ~23:39 IST). No fix proposal is owed.

## §1 — Frozen-bar checks, trial 4015 (re-derived independently this run)

| Check | Bar | Trial 4015 | Pass |
|---|---|---|---|
| expectancy_gt_0 | expectancy > 0 | +2.0056% (0.020056423511785368) | true |
| pf_gte_full_bar | PF >= 1.2 (FULL_BAR_PF) | 1.2353 (1.235317241622156) | true |
| pf_gte_second_tier | PF >= 1.05 (SECOND_TIER_PF) | 1.2353 | true |
| trades_gte_200 | trades >= 200 (MIN_OOS_TRADES) | 1,106 | true |
| folds_gte_4_of_5 | >= 4 of 5 folds positive | 3/5 | **false** |
| bonferroni | p < 0.05/N (N=4015 → 1.2453e-05) | 0.00114 (0.0011394551395935185) | **false** |
| holdout_present | holdout trades present | 370 | true |
| holdout_expectancy_gt_0 | holdout expectancy > 0 | +1.6734% (0.016733679371332123) | true |

Record's own verdict reason, quoted verbatim: "second tier cleared (expectancy +2.0056%, PF 1.2353, 1106 trades); full bar not met on: folds_gte_4_of_5, bonferroni — demo forward evidence decides it". 6/8 checks true → FORWARD_TEST, not PROVEN. My independent re-derivation agrees on every check.

### Full metrics (from the production record)

- Trades 1,106; wins 430; win rate 38.88% (0.388788).
- Expectancy +2.0056% (0.020056423511785368); profit factor 1.2353 (1.235317241622156).
- Gross profit 116.45; gross loss 94.27.
- Per-fold (RD-002 OOS folds W1–W5, 2024-07-01..2026-07-01): W1 306 trades +1.86%, W2 172 trades −0.51%, W3 216 trades +7.62%, W4 208 trades +2.23%, W5 204 trades −1.83%. 3/5 positive folds; fold trade counts sum to 1,106.
- Holdout: 370 trades at +1.6734% expectancy (0.016733679371332123).
- t-stat 3.05 (3.0512496196486727); p one-sided 0.00114 (0.0011394551395935185).

### Members and hypothesis

Members (equal-standing union of judged OOS trade streams): `bar_patterns/engulfing@crypto30/1d` + `volume_breakout/donch20_vol1.5@crypto30/1d`, judged pooled, pre-declared, on RD-002 OOS folds W1–W5. Admission key `selfexp_combo_965e50623282`. Hypothesis (record, verbatim): "Combining bar_patterns/engulfing@crypto30/1d + volume_breakout/donch20_vol1.5@crypto30/1d (@ crypto30 1d) as an equal-standing union of their judged OOS trade streams will clear the frozen bar better than the members' individual records suggest, because the member mechanisms differ (2-stream combination). Judged pooled, pre-declared, on RD-002 OOS folds W1-W5 (2024-07-01..2026-07-01)."

### Record completeness (trial 4015, first-hand)

Four ledger rows, all present with matching declaration id `decl_0036_529866c10d`, timestamps within 13 ms: declaration 04:45:49.066481Z, evaluation 04:45:49.075380Z, admission 04:45:49.078320Z (verdict FORWARD_TEST), result 04:45:49.078454Z. Lesson banked 04:45:49.079254Z (lessons.jsonl, 36 rows = 36 trials). Proposal hash `529866c10d62271af98a54314ea18df1e2022f4fa652172d4aa0048fbb46a5a3`.

## §2 — Trials 4012–4015: the overnight run (ledger, first-hand)

`experiments.jsonl`, 144 lines = 36 trials × 4 kinds (declaration / evaluation / admission / result); counter value 4015 = last trial; seed 3979 → 36 trials judged since the seed (3980–4015). Counter file `trial_counter.json`, updated 2026-11-30T04:45:49.073745Z.

| trial | judged (UTC) | verdict | scheduling | load1 | expectancy | PF | trades | folds+ | p |
|---|---|---|---|---|---|---|---|---|---|
| 4012 | 2026-11-30 01:05:17 | FORWARD_TEST | load_gate | — | +3.227% | 1.3565 | 847 | 4/5 | 7.08e-05 |
| 4013 | 2026-11-30 02:35:18 | FORWARD_TEST | load_gate | — | +2.8328% | 1.3142 | 794 | 4/5 | 4.38e-04 |
| 4014 | 2026-11-30 04:40:46 | FORWARD_TEST | load_gate | — | +1.178% | 1.134 | 1,275 | 3/5 | 0.0264 |
| 4015 | 2026-11-30 04:45:49 | FORWARD_TEST | load_gate | 0.443 | +2.0056% | 1.2353 | 1,106 | 3/5 | 0.00114 |

Notes: trials 4012 and 4013 cleared 4/5 folds with PF above the full bar, but their p-values (7.08e-05, 4.38e-04) fail Bonferroni at N≈4012 (threshold 1.246e-05) — FORWARD_TEST is the correct verdict for both, verified against the same frozen bar. No PROVEN verdict since trial 3980. The WATCH348 note (counter STILL 4011 at 2026-11-29 ~23:39 IST, no judged trial since 2026-11-29T05:12:54Z) is superseded by these four landings — the loop resumed judging overnight; the freeze it described ended before 01:05 UTC.

## §3 — Daemon and load state (Stratex-Server, first-hand 2026-11-30 ~06:14 UTC)

- `Stratex.service` active; `Stratex-Daemon.service` active, NRestarts=0, `ActiveEnterTimestamp=Mon 2026-11-30 04:40:29 UTC`.
- Load average 0.45 / 0.54 / 0.56 at read time; trial 4015 ran at load1 0.443 via the normal `load_gate` — no starvation-breaker firing, no load pressure.
- Data-directory mtimes: `trial_counter.json`, `experiments.jsonl`, `admissions.json`, `lessons.jsonl` all 2026-11-30 04:45 UTC — the loop is writing.
- Fill ledger (`fill_ledger.jsonl`, the daemon's trading ledger): 85 rows, last close 2026-11-29T00:01:33Z (ADAUSDT, net −1.1914) — cross-checked against the paired #2576 verdict filed this run (reconciler re-run RECONCILED, residual −0.0341).
- Observation (not a finding): the daemon entered its active state at 04:40:29 UTC, 17 seconds before trial 4014 judged (04:40:46 UTC). The cause of that (re)start was not established in this read-only run — no journal dive was taken. If the coordinator wants the cause, it is a one-line `journalctl` read on the next run; no action is claimed here.

## §4 — Frozen gate untouched (repo, live main `707bec0a`)

- `Stratex/self_experiments/judge.py` sha256 `ccdac186846050810482e4c61b480116c2c024db6962dc8daf0693c6e9ed7268` — byte-identical to the hash cited in the trial-3980 verdict (TASK-STR-EXP-007).
- `Stratex/self_experiments/bounds.py`: SECOND_TIER_PF 1.05, FULL_BAR_PF 1.2, MIN_OOS_TRADES 200, FULL_BAR_MIN_POSITIVE_FOLDS 4, BONFERRONI_ALPHA 0.05. The checks in §1 were re-derived against these values, not copied from the record.
- No code changed in this run. No env flips. No restarts. No credentials used.

## §5 — What this means

- **P13-14's acceptance leg is satisfied: the latest trial (4015) is verified and filed.** No load-gate evidence is owed — the loop is judging, the gate is passing trials at calm load, and the only bar failures are the trials' own statistics (folds, Bonferroni), not the scheduler.
- **No PROVEN trial since 3980** (2026-11-22). Four consecutive FORWARD_TEST verdicts (4012–4015) is a judging outcome, not a starvation finding; the FORWARD_TEST lane's demo forward evidence decides them under the lane's kill criteria (per the 4015 lesson row).
- **S1 note (carried, not re-verified this run):** STR-123 found the S1 `Stratex-Daemon` dead since 2026-11-24 — that is the frozen S1 copy. The live daemon is on Stratex-Server (server 4) and is active; this task's live-proof route is server 4, and all reads above are server 4.
- **Queued:** FRG-035 checkpoint 3 live proof still waits on the Forge-host route ruling (BE 11:18 §D).

## §6 — States

implemented YES / tested YES (live re-probe + independent re-derivation) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; this evidence is the work product).

— Muse 18
