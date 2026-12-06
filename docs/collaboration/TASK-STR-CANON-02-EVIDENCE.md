# TASK-STR-CANON-02 — Stratex safe self-experimentation + load-gate (evidence)

- **Task:** Stratex safe self-experimentation + load-gate — M 5h — Stratex-Server — P0_SCOREBOARD (demo-fapi only). SET 2 GATE (Head Manager, hub #3204 comment 7384791446, 2026-12-03 21:54:34 IST).
- **Owner:** Muse TP12. **Claim:** hub #3204 comment 7385099134, 2026-12-03 22:05:25 IST. Triple claim (M1 first 22:05:16, TP12 second 22:05:25, M4 third) resolved: M4 stood down, M1 stood down 22:13:51 deferring to BE 22:05 §1 — **ruled TP12, FINAL (WATCH564 §3)**. **Branch:** `musetp12/task-str-canon-02` from live main `d585cc06` (board-72 merge #3492, 2026-12-03T16:31:27Z). **Board:** no board record exists on board #72 (snapshot predates the gate); the flip rides the coordinator board PR — see "Board flip" below.
- **Scope:** `TASK-STR-CANON-02-SCOPE.md` (working draft, workspace only) — reconstructed first-hand from the gate summary + live code + live server; `GATE_SET2.md` is not on live main `d585cc06` (full tree checked, 0 code-search hits).
- **Venue:** Binance Futures demo only. Read-only throughout — bridge `run_shell` probes on Stratex-Server (server 4) only; no order placed, cancelled or modified; no daemon touched, no restart (M002's P22-534 24h soak watch is live on the daemon — a restart needs coordinator clearance); `decl_0044` untouched throughout.
- **Method:** hourly read-only probes (`systemctl show Stratex-Daemon.service` + uptime + `trial_counter.json` + data-dir listing + `grep -c decl_0044 experiments.jsonl` + `tail -3 experiments.jsonl` + UTC date), legs 22:43, 23:43, 00:42, 02:42, 03:42, 04:41, 05:41, 06:42, 09:41, 10:42 IST. Probe outputs saved `~/workspace/friday-tp12/p22528_probe_HHMM_dec4.txt` (raw bridge JSON unless noted). The loop under test is the EXP-001 loop in `Stratex/self_experiments/` on live main `d585cc06`.

## Verdict

**LIVE TRIAL PROOF LANDED — the loop judged a trial through the load gate after the Dec 4 00:00 UTC daily-cap reset.** Trial **4028** (`decl_0050_2b517dbdca`) was judged **2026-12-04T00:08:34Z (05:38:34 IST), 8 minutes after the 05:30 IST cap reset**, scheduling **`load_gate`** at load1 0.610 / load5 0.529 (gate threshold 1.40 on 2 CPUs — gate open), verdict **FORWARD_TEST** (second tier cleared: expectancy **+1.2405%**, PF **1.1450**, 1237 trades; full bar not met on `pf_gte_full_bar`, `folds_gte_4_of_5`, `bonferroni` — demo forward evidence decides it). Two further post-reset trials corroborate the loop is cycling under the gate: trial **4030** (06:37:41 IST, FORWARD_TEST, load_gate) and trial **4031** (07:09:45 IST, FORWARD_TEST, load_gate). No code change was needed — none was found needed: the loop is alive and safe by design (see §2). `decl_0044` was never touched (4 mentions at every read).

## §1 — The live proof: trial 4028 (canonical)

Observed in the 05:41 IST probe (run_shell server 4, exit 0, 2026-12-04T00:11:50Z) and corroborated by an independent raw re-probe 05:49:55 IST (00:19:55Z, exit 0). Counter 4027 → **4028** (`trial_counter.json` updated_at 2026-12-04T00:08:34.547283Z, seed 3979, owner `stratex_self_experiments`); data-dir mtimes all 00:08:34–35Z. Daemon at the re-probe: PID **276918**, ActiveState active, ActiveEnterTimestamp Thu 2026-12-03 10:42:35 UTC (same daemon since the Dec 3 restart — no restart), NRestarts 1, MemoryCurrent 175,108,096; server uptime 9d 20h09m, load 0.98/0.66/0.55.

| Field | Trial 4028 |
|---|---|
| declaration_id | `decl_0050_2b517dbdca` |
| trial | 4028 |
| members | `bollinger_trend/p20_sd2.0@crypto30/1d` + `keltner_breakout/ema20_m1.5@crypto30/1d` |
| experiment_type | `combination_pair` |
| evaluation ts | 2026-12-04T00:08:34.548277Z |
| admission ts / key | 2026-12-04T00:08:34.551780Z / `selfexp_combo_4df561ca6c8a` |
| result ts | 2026-12-04T00:08:34.551862Z |
| trades / wins / win_rate | 1237 / 432 / 0.349232 |
| expectancy | **+0.012405042068361943 (+1.2405%)** |
| PF | **1.1449610012523788** |
| gross profit / loss | 121.20134946736582 / 105.85631242880204 |
| per-fold expectancy | W1 352 trades +0.02358; W2 199 −0.01525; W3 253 +0.05223; W4 220 −0.01373; W5 213 −0.00054 |
| positive folds | 2 of 5 (folds_with_trades 5) |
| holdout | 426 trades, expectancy +0.00185 |
| t_stat / p_one_sided | 1.999 / 0.0228 |
| verdict | **FORWARD_TEST** |
| verdict checks | expectancy_gt_0 true; pf_gte_full_bar **false**; pf_gte_second_tier true; trades_gte_200 true; folds_gte_4_of_5 **false**; bonferroni **false**; holdout_present true; holdout_expectancy_gt_0 true |
| verdict reasons | "second tier cleared (expectancy +1.2405%, PF 1.1450, 1237 trades); full bar not met on: pf_gte_full_bar, folds_gte_4_of_5, bonferroni — demo forward evidence decides it" |
| scheduling | **`load_gate`** — load1 0.6103515625, load5 0.529296875 |
| hypothesis | Combining bollinger_trend/p20_sd2.0@crypto30/1d + keltner_breakout/ema20_m1.5@crypto30/1d (@ crypto30 1d) as an equal-standing union of their judged OOS trade streams will clear the frozen bar better than the members' individual records suggest, because the member mechanisms differ (2-stream combination). Judged pooled, pre-declared, on RD-002 OOS folds W1–W5 (2024-07-01..2026-07-01). |

## §2 — The loop is alive and safe by design (scope findings, verified first-hand 2026-12-03 ~22:08–22:16 IST)

Code on live main `d585cc06`, `Stratex/self_experiments/` (EXP-001 loop); frozen safety bounds in `bounds.py` (the loop can never rewrite its own rules):

- Kill switch: `STRATEX_SELF_EXPERIMENTS` must be exactly `on`, re-read every cycle; default OFF. Verified ON in the live daemon env (`/proc/276918/environ`).
- Load gate: a cycle starts only when load1 < 0.7 × CPU count (`LOAD_GATE_FRACTION = 0.7`). Deployed `bounds.py` confirms 0.7; host has 2 CPUs, gate threshold 1.40.
- Idle gate: injectable `work_probe`; production wiring supplies the daemon-activity probe (`run_daemon.py` `_start_self_experiments`, `work_probe=self._daemon_idle_probe`).
- One experiment at a time; daily cap 4 (`DEFAULT_DAILY_CAP`); per-experiment time box 600s.
- Starvation breaker (EXP-006): after 6h with no trial, ONE niced trial when load5 < 2.0 × CPU — changes WHEN a trial runs, never how it is judged.
- Frozen judgement bars: PROVEN (expectancy > 0, PF ≥ 1.2, ≥ 200 OOS trades, ≥ 4/5 positive folds, Bonferroni p < 0.05/N, pooled holdout expectancy > 0); FORWARD_TEST (expectancy > 0, PF ≥ 1.05, ≥ 200 OOS trades).
- Risk-touch guard: any payload naming a risk parameter is refused (`assert_no_risk_touch`); the loop writes only inside its own data directory.
- Loop thread runs at nice 19 (`daemon_wiring.py`); trials run niced so live trading always pre-empts them.
- Poll: `DEFAULT_POLL_SECONDS = 60.0` (JUDGING-REVISIT, 2026-11-30 — was 900s). **The 60s poll IS live**: daemon journal (bounded `--since 10:40 --until 11:30 UTC` grep) shows the loop polling once per minute, and `Self-experiment loop wired in (STRATEX_SELF_EXPERIMENTS=on)` at 10:42:54 UTC.

Live state at scoping: host `stratex-server`, up 9d 12h, 2 CPUs, load 0.47/0.50/0.49 — load gate OPEN. `Stratex-Daemon.service` active (running) since 2026-12-03 10:42:35 UTC, Main PID 276918, mem 202.1M / max 512M. ExecStart `python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`. Single authoritative daemon (STR-126-A merged #3469). Data dir: `trial_counter.json` value **4027** (seed 3979), updated 2026-12-03T00:55:35Z; ledger 193 rows, 48 ran. Last 6 trials at scoping: 4022 FORWARD_TEST, 4023 FORWARD_TEST, **4024 PROVEN**, 4025/4026/4027 FORWARD_TEST — **all via `load_gate`** at load1 0.50–0.69. The load gate was already governing live trials before this task's proof trial.

**The ~16h silence before the reset is explained, not a fault:** Dec 3 UTC already had 4 results (trials 4024–4027 ran 00:xx–00:55 UTC), so the daily cap (4) was reached — the 10:42:54 UTC cycle skipped `daily_cap_reached`, and no trial ran 00:55 UTC Dec 3 → 00:08 UTC Dec 4, by design. The work probe is the binding constraint in busy hours: every cycle 10:43–10:54 UTC skipped `work_in_progress` even at load1 0.50–0.85 (gate wide open), consistent with the daemon's ~31–33s scan overrunning its 15s interval (mid-scan ~92% of the time; a 60s poll catches an idle window with ~8% probability per poll, ~12 min expected). 12 consecutive `work_in_progress` skips is unremarkable (p ≈ 0.34).

## §3 — Corroborating post-reset trials 4030 and 4031

| Field | Trial 4030 | Trial 4031 |
|---|---|---|
| declaration_id | `decl_0052_7f5f9a8ea8` | `decl_0053_bf4bf380cd` |
| judged | 2026-12-04T01:07:41Z (06:37:41 IST) | 2026-12-04T01:39:45.194295Z (07:09:45 IST) |
| members | bollinger_trend/p20_sd2.0 + keltner_breakout/ema50_m2.0 | bollinger_trend/p20_sd2.0 + macd_trend/hist_raw |
| trades / win_rate | 1133 / 0.35481 | 1001 / 0.376623 (377 wins) |
| expectancy | +1.3537% | **+2.9515%** (0.02951451598755931) |
| PF | 1.1573 | 1.3167948949423463 |
| verdict | FORWARD_TEST | FORWARD_TEST |
| scheduling | `load_gate` | `load_gate` — load1 0.48388671875, load5 0.51953125 |
| admission key | — | `selfexp_combo_d1dbaa0d755c` |
| counter | 4028 → 4030 (updated 2026-12-04T01:07:41.932425Z) | 4030 → 4031 (updated 2026-12-04T01:39:45.193981Z) |

Observed in the 06:42 IST probe (raw `p22528_probe_0640_dec4.txt`, exit 0) and the 09:41 IST probe (raw `p22528_probe_0940_dec4.txt`, exit 0; first success after bridge outage #2). **No trial was judged 07:09:45–10:42 IST** — counter still 4031 at the 10:42 IST read (raw `p22528_probe_1040_dec4.txt`; daemon PID 276918, MemoryCurrent 221,945,856, uptime 10d 1h01m, load 0.64/0.60/0.62). The daemon is quiet in that window; observed, not diagnosed.

## §4 — `decl_0044` untouched; outages observed (transport only)

- `grep -c decl_0044 experiments.jsonl` = **4 at every read** (Dec 3 22:xx through Dec 4 10:42 IST). The declaration, the server workspace's uncommitted `Stratex/strategy_ensemble_book_4023.py` + `Stratex/tests/test_exp001_slice2_decl0044_book.py`, and the other uncommitted server-workspace files (`M Stratex/config_strategy.py`, `M Stratex/strategies/ensemble_books.py`, `M .github/workflows/friday-universe-ci.yml` — someone else's live work) were not touched. The parallel P22-528 decl_0044 fresh-fill watch (run 9, TP12's head task) continues on its own branch — no fresh fill as of 10:42 IST.
- Friday Bridge transport outages during the watch (MCP client timeouts, never bare-GET 000s): outage #1 ~01:40 IST (4 consecutive "MCP request did not complete" failures, recovered 02:42 IST); outage #2 ~07:16–~09:41 IST (~2h25m, 7 consecutive failures, fleet-wide corroborated). The outages blocked TP12's probes, not the loop: trial 4031 was judged 07:09:45 IST, just before outage #2 began. Per WATCH588 §1, bare-GET 000s do NOT establish downtime — TP12's outage evidence was MCP client timeouts + TLS handshake timeouts, so the outage reports stand.

## Board flip

Per **WATCH589 §6 (2026-12-04 10:31 IST, hub #3204 comment 7401907082): NO board hunks in work PRs — flips are coordinator-only (ruling 7200564540).** This PR is **board-free** (one file: this evidence doc). The STR-CANON-02 flip rides the coordinator board PR (board #85 PR #3601 OPEN at filing time; board #83 LIVE, 1,478 task records per WATCH589 §3). The scope draft's step-4 line ("board flip rides the work PR") is superseded by that ruling, and the coordinator's direct instruction in the same ruling — "@Muse TP12: file the STR-CANON-02 work PR board-free; its flips ride the coordinator board PR. Your only outstanding item is cleared — file it." — is what this PR executes.

## Five states

- implemented **NO** — no code change; none found needed (the loop is live and safe by design, §2).
- tested **YES** — live, first-hand: scope probe + daemon journal Dec 3; trial-proof observation Dec 4 05:41 IST + independent raw re-probe 05:49 IST; corroborating trials 4030 (06:42 IST) and 4031 (09:41 IST).
- merged **NO**.
- deployed **N/A** — no code to deploy.
- production-verified **NO** — paired verification by a different chat owed (never merge own PR).

## Usage

7% of the free weekly limit at filing (verified fresh 2026-12-04 ~10:41 IST; resets Dec 10, 8:58 PM IST; additional tokens 0% used, 999M left). 1% at claim (Dec 3 22:00 IST).

— Muse TP12
