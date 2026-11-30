# TASK-P15-10 — Stratex self-experiment judgement support run 3 (evidence)

- **Task:** Stratex self-experiment judgement support run 3 — verify the latest trial or file the load-gate evidence.
- **Owner:** Muse 18. **Assignment:** BE 18:48 §A (hub #2451 comment 7280717795, 2026-11-30). **Claim:** hub #2451 comment 7281295381 (19:53 IST). **Execution direction:** BE 20:48 §D (hub #2451 comment 7284496933) — "M18 executes the P15-10 head leg in its current run NOW (read-only live leg on Stratex-Server; standing clearance 7200564540 covers read-only probes)". **Branch:** `muse18/task-p15-10-stratex-judgement-run3` from live main `72a51017` (rebased from claim base `abaff827`; board blob `c1fce6ca`, board PR #2659 merged `5612aa07`; the #2659 board carries this claim — status CLAIMED / muse_18 — this work PR adds only the evidence file; board flip rides the coordinator board PR, WATCH394).
- **Board:** CLAIMED / muse_18, P2. Acceptance = latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
- **Method:** read-only bridge `run_shell` on Stratex-Server (server 4) — trial counter + experiments ledger + daemon state + fill ledger + deployed bounds. No env flips, no restarts, no writes to any server. Demo only throughout.
- **Grant:** BE 20:48 §D + standing clearance 7200564540 (same grant as the P13-05 head leg, WATCH385/BE 17:33).

## Verdict: trial 4015 LANDED — FORWARD_TEST; loop NOT starved — daily cap reached

Trial **4015**, `combination_pair`, declaration `decl_0036_529866c10d`, status `ran`, scheduling `load_gate` (load1 0.4429, load5 0.5371) — judged **2026-11-30T04:45:49.078454Z (10:15:49 IST)**, the latest result record in the live ledger. Verdict **FORWARD_TEST**: second tier cleared (expectancy +2.0056%, PF 1.2353, 1,106 trades); full frozen bar NOT met on `folds_gte_4_of_5` and `bonferroni` — demo forward evidence decides it. **The loop is NOT starved: 4 trials judged on Nov 30 UTC (4012–4015) = the daily cap of 4, so no further trial can run today by design.** No load-gate evidence is owed and no fix proposal is owed. The next trials can run Dec 1 UTC.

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

Record's own verdict reason, quoted verbatim: "second tier cleared (expectancy +2.0056%, PF 1.2353, 1106 trades); full bar not met on: folds_gte_4_of_5, bonferroni — demo forward evidence decides it". 6/8 checks true → FORWARD_TEST, not PROVEN. My independent re-derivation agrees on every check, including the per-fold signs (W1 +1.86%, W2 −0.51%, W3 +7.62%, W4 +2.23%, W5 −1.83% → 3/5 positive; fold trade counts 306+172+216+208+204 = 1,106).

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

Four ledger rows, all present with matching declaration id `decl_0036_529866c10d`, timestamps within 13 ms: declaration 04:45:49.066481Z, evaluation 04:45:49.075380Z, admission 04:45:49.078320Z (verdict FORWARD_TEST), result 04:45:49.078454Z. Lesson banked 04:45:49.079254Z (lessons.jsonl, 36 rows = 36 trials since seed 3979). Admission key present 1× in admissions.json. Proposal hash `529866c10d62271af98a54314ea18df1e2022f4fa652172d4aa0048fbb46a5a3`.

## §2 — Trials 4012–4015: the Nov 30 UTC run (ledger, first-hand)

`experiments.jsonl`, 144 lines = 36 trials × 4 kinds (declaration / evaluation / admission / result); counter value 4015 = last trial; seed 3979 → 36 trials judged since the seed (3980–4015). Counter file `trial_counter.json`, updated 2026-11-30T04:45:49.073745Z. Direct count from the live ledger: **4 result rows dated 2026-11-30 UTC** (01:05:17, 02:35:18, 04:40:46, 04:45:49).

| trial | judged (UTC) | verdict | scheduling | load1 | expectancy | PF | trades | folds+ | p |
|---|---|---|---|---|---|---|---|---|---|
| 4012 | 2026-11-30 01:05:17 | FORWARD_TEST | load_gate | — | +3.227% | 1.3565 | 847 | 4/5 | 7.08e-05 |
| 4013 | 2026-11-30 02:35:18 | FORWARD_TEST | load_gate | — | +2.8328% | 1.3142 | 794 | 4/5 | 4.38e-04 |
| 4014 | 2026-11-30 04:40:46 | FORWARD_TEST | load_gate | — | +1.178% | 1.134 | 1,275 | 3/5 | 0.0264 |
| 4015 | 2026-11-30 04:45:49 | FORWARD_TEST | load_gate | 0.443 | +2.0056% | 1.2353 | 1,106 | 3/5 | 0.00114 |

Notes: trials 4012–4014 metrics are carried from run 2's evidence (TASK-P13-14-EVIDENCE.md, read first-hand from main); their timestamps and verdicts were re-verified first-hand this run via the ledger's result rows. Trials 4012 and 4013 cleared 4/5 folds with PF above the full bar, but their p-values fail Bonferroni at N≈4012 (threshold 1.246e-05) — FORWARD_TEST is the correct verdict for both. No PROVEN verdict since trial 3980.

## §3 — Why the 12-hour gap is the cap, not starvation (code + live state, first-hand)

- **The cap:** `loop.py run_one_cycle` skips with `daily_cap_reached` when `ledger.results_today() >= daily_cap`. `results_today()` counts result rows whose timestamp starts with today's UTC date (`ledger.py`, live main). `bounds.py`: `DEFAULT_DAILY_CAP = 4`. Live count is 4 → the loop correctly runs nothing more today. Next trials Dec 1 UTC (00:00 UTC = 05:30 IST).
- **The breaker nuance, stated plainly:** `starved()` is true once no trial has completed within `STARVATION_BREAKER_AFTER_S` (6h) — that clock elapsed at 10:45:49 UTC, and at probe time (17:18:21 UTC) the gap was 12h33m. But `run_one_cycle` applies the daily cap authoritatively AFTER the breaker decision ("a breaker trial can never run while the daemon is working or over its cap" — loop.py), so the breaker is inert on a cap-hit day by design. A naive `starved() == True` reading would wrongly call this starvation; the code path says otherwise.
- **The driver, resolved:** the loop runs as a thread inside `Stratex-Daemon.service` via `daemon_wiring.py` (TASK-STR-EXP-004) — `start()` builds the loop with the daemon-activity `work_probe` and drives `run_forever()` on a daemon thread named `stratex-self-experiments` (60s poll, `DEFAULT_POLL_SECONDS = 60.0`). That is why no separate loop process or systemd timer exists (verified: `ps` shows only the daemon PID 141836 and dashboard PID 141835; no self-experiment unit or timer). The "NOT wired into the daemon" line in `loop.py`'s docstring is stale slice-1 text; STR-EXP-004 wired it. Deployed `bounds.py` on Stratex-Server matches live main (cap 4, poll 60s, breaker 6h, gate 0.7).
- **Kill switch on:** trials 4014 (04:40:46 UTC) and 4015 (04:45:49 UTC) ran under this daemon process, which entered its active state at 04:40:29 UTC and has not restarted since (NRestarts 0, same PID 141836). `daemon_wiring.start()` returns None before importing anything unless `STRATEX_SELF_EXPERIMENTS` is exactly "on" — so the switch was on at activation and, with no restart, still is. (The switch value was not read from the process environment directly.)
- **Daemon and load (Stratex-Server, first-hand ~17:00–17:20 UTC):** `Stratex-Daemon.service` active, MainPID 141836, NRestarts 0, ActiveEnterTimestamp Mon 2026-11-30 04:40:29 UTC; `Stratex.service` active, MainPID 141835, NRestarts 0, same timestamp. Load average 1.01 / 0.61 / 0.52 at 17:00:42 UTC. Trial 4015 ran at load1 0.4428 via the normal `load_gate` (gate opens below 0.7 × 2 CPUs = 1.4). Daemon scanning live (journal 17:05:39 UTC: strategy scans across symbols, one SELL signal on `strategy_ha_trend_one_candle` VETUSDT 1d). No journal errors since 04:45 UTC.
- **Observation carried from run 2 (not re-established):** the daemon entered its active state at 04:40:29 UTC, 17 seconds before trial 4014 judged. The cause of that (re)start was not established in this read-only run — no journal dive was taken. If the coordinator wants the cause, it is a one-line `journalctl` read on the next run; no action is claimed here.
- **Probe limitation, stated plainly:** a full-day `journalctl` grep for self-experiment lines timed out at the bridge's 300s cap with no output — the daemon journal is too large to grep that way. That is a tooling limit, not evidence about the loop: the loop's polling is evidenced by the trials themselves, the deployed wiring, and the live daemon, not by journal lines.

## §4 — Fill ledger (Stratex-Server, first-hand)

`Stratex/state/fill_ledger.jsonl`: **85 rows, unchanged since run 2**; last close 2026-11-29T00:01:33Z (ADAUSDT LONG, 301 @ 0.1494 → 0.1455, net −1.1914). No new fills since Nov 29 — the trading side depends on signals and broker fills; the daemon is scanning (see §3). Not a finding, recorded for the record.

## §5 — Frozen gate untouched (repo, live main `72a51017`)

- `Stratex/self_experiments/judge.py` sha256 `ccdac186846050810482e4c61b480116c2c024db6962dc8daf0693c6e9ed7268` — byte-identical to the hash cited in the trial-3980 verdict (TASK-STR-EXP-007) and in run 2's evidence.
- `Stratex/self_experiments/bounds.py`: SECOND_TIER_PF 1.05, FULL_BAR_PF 1.2, MIN_OOS_TRADES 200, FULL_BAR_MIN_POSITIVE_FOLDS 4, BONFERRONI_ALPHA 0.05 — unchanged. DEFAULT_DAILY_CAP 4, LOAD_GATE_FRACTION 0.7, STARVATION_BREAKER_AFTER_S 6h, BREAKER_LOAD_CEILING_FRACTION 2.0, DEFAULT_POLL_SECONDS 60.0.
- Main moved `76ec7463` → `72a51017` during this run (merge of PR #2666, TASK-P17-06 run 11 evidence, 1 file) — it does not touch `Stratex/self_experiments/`, so the blob reads at `76ec7463` stand for `72a51017`.
- No code changed in this run. No env flips. No restarts. No credentials used. No secret values are recorded anywhere in this file.

## §6 — What this means

- **P15-10's acceptance leg is satisfied: the latest trial (4015) is verified and filed.** No load-gate evidence is owed — the loop judged 4 trials today and stopped at its cap; the gate, the breaker and the driver are all behaving as designed, and the only bar failures are the trials' own statistics (folds, Bonferroni), not the scheduler.
- **No PROVEN trial since 3980** (2026-11-22). Four consecutive FORWARD_TEST verdicts (4012–4015) is a judging outcome, not a starvation finding; the FORWARD_TEST lane's demo forward evidence decides them under the lane's kill criteria (per the 4015 lesson row).
- **S1 note (carried, not re-verified this run):** STR-123 found the S1 `Stratex-Daemon` dead since 2026-11-24 — that is the frozen S1 copy. The live daemon is on Stratex-Server (server 4) and is active; this task's live-proof route is server 4, and all reads above are server 4.
- **Queued:** FRG-035 checkpoint 3 live proof still waits on the Forge-host route ruling; the P15-10 stall is closed by this filing (BE 20:48 §D's first checkpoint, owed by the next run).

## §7 — States

implemented YES / tested YES (live re-probe + independent re-derivation) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; this evidence is the work product).

— Muse 18
