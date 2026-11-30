# TASK-STR — Stratex judging-leg REVISIT: the counter did NOT advance — corrected diagnosis + probe-poll fix

- **Task:** Revisit the judging-leg diagnosis. The hub completion (7261033636, ~00:37 IST Nov 30) committed: "counter should advance past 4011 after 05:30 IST Nov 30; if not by ~06:00 IST, the loop thread is dead after all and this diagnosis must be revisited." The advance did NOT happen — the revisit is triggered. Correct the diagnosis, find why no trial ran after the cap reset, propose the corrected fix. Do NOT deploy, do NOT restart, do NOT open a PR.
- **Owner:** Muse 14. **Revisit claim:** the judging leg's hub completion 7261033636; the failure was first-hand probed by the parent ~06:14 IST Nov 30 and reported on hub #2451 comment 7265425594 (~06:06 IST). This subagent session carried the revisit.
- **Branch:** `muse14/task-stratex-revisit` from main `5361e790` (remote branch verified via ls-remote at `5361e790f4e97eb4f2dba75fabab760c3ea67fb3` before pushing; no board record for this task — rides the next board PR, coordinator-only).
- **Method:** read-only live probes via the bridge (`run_shell`, standing clearance 7200564540) on Stratex-Server (server 4). No env flip, no restart, no deploy, no server state touched. Code + tests changed locally only; the fix is NOT deployed.
- **States:** implemented YES (fix + tests on branch) / tested YES (local, see §6) / merged NO / deployed NO (needs coordinator clearance + CD) / production-verified NO (live proof pending — see §5).

## ADDENDUM — live confirmation: trial 4012 ran at 01:05:17 UTC (2026-11-30 01:20 UTC probe)

**The counter advanced past 4011 while this revisit was being written.** Trial **4012** ran at **2026-11-30T01:05:17.434Z** — the 01:05 poll (the 4th poll after 00:20, 00:35, 00:50) landed in an idle window, exactly the ~8% mechanism diagnosed in §3. This **live-confirms** the corrected diagnosis:

- Counter: **4012**, `updated_at` 2026-11-30T01:05:17.431527Z (was 4011).
- Trial 4012: `combination_pair` (bar_patterns/engulfing + vol_adaptive_trend/ema12_26_nogate, crypto30 1d), **FORWARD_TEST** (expectancy +3.2270%, PF 1.3565, 847 trades, 4/5 positive folds; full bar not met on Bonferroni), `scheduling: load_gate`, **load1 0.698, load5 0.944** — the normal load gate opened and the probe was True.
- bot.log.2 carries: `self-experiment trial 4012 ran via load_gate: FORWARD_TEST` (01:05:17.993776Z). The G7 logging fix works end-to-end (skip lines AND trial lines).
- Nov 30 UTC trials: **1** (4012). The "0 trials on Nov 30 UTC" in §1/§2 is superseded by this addendum — the count is now 1, and the cap is 1/4.
- **The starvation diagnosis stands and the fix is still needed:** it took 4 polls over ~45 min (00:20–01:05) to catch one idle window. A single trial landing on an ~8% chance does not make the loop reliable — the 60s poll (§4) is what makes it catch a window within ~12 min (expected) instead of by luck. The hub completion's "if not by ~06:00 IST, the loop thread is dead" condition is moot in the dead-thread sense: the counter advanced at 06:35 IST (01:05 UTC), proving the thread was never dead — it was starved.
- **Live proof (§5) is now partially met:** the counter DID advance past 4011 with a newly judged trial in `experiments.jsonl`. What remains for full production verification is the fix deployed and trials running reliably (not by luck) on subsequent days.

## Verdict — CORRECTED DIAGNOSIS

**THE LOOP IS ALIVE AND THE G7 LOGGING FIX WORKS. THE TRIALS ARE STARVED BY THE DAEMON-ACTIVITY PROBE — NOT THE CAP, NOT A DEAD THREAD, NOT THE LOAD GATE.**

- The original judging diagnosis ("the counter is at the daily cap, the loop is healthy, it will resume after 00:00 UTC") was **wrong**. The cap explained Nov 29's 4/4, but it did NOT explain Nov 30: after the cap reset at 00:00 UTC, **0 trials ran by 00:57 UTC** (counter still 4011, `experiments.jsonl` frozen at Nov 29 05:12:54Z).
- The G7 logging fix (PR #2507, merged 41e1a01b, deployed) **works**: bot.log now carries the loop's cycle lines (`self_experiments.loop`). The parent's "0 self-experiment lines in bot.log" was a **false negative** — bot.log rotates every ~10 min at 10 MB, so the current file only covered a few minutes. The 3 skip lines are in the backups (see §1).
- Every observed cycle skips on **`work_in_progress`** — the daemon-activity probe (`_daemon_idle_probe` = `not _scan_in_progress`) returns False at every poll. The load gate is **OPEN** (load1 0.69–0.75 < 1.4) and the cap is **0/4**. The probe is the **sole** blocker.
- **Why the probe never opens:** the daemon's scan takes **~31–33s** (measured from bot.log.1 evaluation bursts, §3) while the scan interval is **15s** — the scan overruns the interval, so the daemon is mid-scan **~92% of the time** and the probe is True only in the **~1–6s idle windows** between scans. The loop polls every **900s** (15 min) and checks the probe once per poll; a single instantaneous check has only a **~8% chance** of landing in an idle window. Over 3 polls the chance of missing all three is ~78%; over 11 polls since the restart, ~40%. The Nov 29 trials (00:12, 00:57, 02:12, 05:12 UTC) were the rare polls that happened to land in an idle window.
- The ordering hypothesis (the wiring is a no-op because the logger isn't configured yet) is **wrong on the code and on the evidence**: `get_logger("stratex_daemon")` runs at module import (`run_daemon.py:26`), long before `_start_self_experiments()` calls `daemon_wiring.start()`; and the live cycle lines in bot.log prove the wiring works.
- **The fix:** `DEFAULT_POLL_SECONDS` 900 → 60 (bounds.py). A 60s poll samples the probe ~15x more often and catches an idle window within ~12 min (expected), so trials run on the days the load gate opens. The daily cap (4) still bounds the trials; the judgement bars, the load gate, and the breaker are unchanged. A separate operational finding (the daemon's scan overruns its 15s interval) is noted in §4 — fixing that is a coordinator/owner decision, not part of this fix.

## §1 — Live state on Stratex-Server (server 4), probed 2026-11-30 00:45–01:03 UTC

| Item | Value |
|---|---|
| Hostname | stratex-server |
| Load at probes | 00:44 UTC: 1.73 / 1.23 / 0.91; 00:57 UTC: 0.99 / 0.96 / 0.93 (gate 1.4, breaker ceiling 4.0) |
| `Stratex-Daemon.service` | active, running, MainPID 134598, NRestarts=0, MemoryCurrent ~264 MB |
| `Stratex.service` | active, running, MainPID 134597 |
| Both started | **2026-11-29 22:04:57 UTC** (restart ~2h after the PR #2507 merge; old PID 74531 gone) |
| Kill switch (daemon environ, PID 134598) | `STRATEX_SELF_EXPERIMENTS=on` |
| Counter (`trial_counter.json`) | **4011**, `updated_at` 2026-11-29T05:12:54.082440Z — **unchanged** |
| Ledger (`experiments.jsonl`) | last written 2026-11-29 05:12:54.085Z (trial 4011 admission + result) — **frozen** |
| Nov 30 UTC trials | **0** (grep count 0) |
| Fix in live code | `daemon_wiring.py` contains `_wire_loop_logging` (line 170), called in `start()` (line 237), `thread.start()` at line 245; `.pyc` exists; `daemon_wiring.py` mtime 2026-11-29 22:04:41 UTC (16s before daemon start), `.pyc` mtime 22:05:15 UTC (imported at startup) — **the running daemon HAS the fix** |
| `SCAN_INTERVAL_SECONDS` (daemon environ) | **15** |
| Heartbeat (`daemon_heartbeat.json`, 00:59:31Z) | status RUNNING, pid 134598, scan_count 459, scan_interval_seconds 15.0, last_strategy_evaluation 00:58:16Z, last_cycle scanned 2310, symbols 30 |
| Daemon threads | 7 total (6 "python" + 1 jemalloc_bg_thd) — no thread visibly named `stratex-self-experiments` (names may truncate at 15 chars or not propagate; inconclusive, and the cycle logs below settle it) |
| bot.log rotation | **~10 min per file at 10 MB** (5 backups kept) — the parent's "0 self-experiment lines" read only the current file, which covered ~2.5 min |

**The 3 self-experiment lines (component `self_experiments.loop`, from bot.log.1/.2/.4):**

| Time (UTC) | Line |
|---|---|
| 00:20:17Z | `self-experiment cycle skipped: work_in_progress (load1=0.75390625 load5=1.02978515625)` |
| 00:35:17Z | `self-experiment cycle skipped: work_in_progress (load1=0.74365234375 load5=0.54638671875)` |
| 00:50:17Z | `self-experiment cycle skipped: work_in_progress (load1=0.69189453125 load5=0.998046875)` |

- Exactly 15 min apart — matching `DEFAULT_POLL_SECONDS = 900`. The loop **is** running and cycling on schedule.
- All three: `work_in_progress`. **Not** `host_load_gate` (load1 0.69–0.75 < 1.4, so the normal gate OPENS), **not** `daily_cap_reached` (0/4 on Nov 30). The breaker is irrelevant (it only matters when the gate is closed).
- No "wired in" / "wiring failed" line survives in any bot.log backup (backups only cover ~00:09–00:56 UTC; a 22:05 UTC wired-in line has rotated out). It is not needed: the cycle lines above prove the loop started, is cycling, and is logging.

## §2 — The original diagnosis, and where it was wrong

- **What was right:** the counter was at the daily cap on Nov 29 (4 trials, 00:12/00:57/02:12/05:12 UTC, all FORWARD_TEST via `load_gate`); the G7 logging gap was real; the fix (wire the loop logger) was correct and is now live and working.
- **What was wrong:** the diagnosis concluded the loop was "healthy and due to resume at Nov 30 00:00 UTC". It treated the cap as the *cause* of the freeze. The cap was only the *coincident limiter* on Nov 29 — after 4 trials ran, the cap blocked the rest of the day, which masked the probe starvation. The loop was already starved by the probe on Nov 29: of ~96 polls that day, only the ~4 that landed in an idle window ran a trial (and the cap then stopped it at 4). The diagnosis could not see the probe skips because the logging was absent — the very gap the fix closed. Once the fix made the skips visible, the probe is the only skip reason observed.
- **The correction:** the loop is alive, the wiring works, the cap is not the blocker on Nov 30, the load gate is open — the daemon-activity probe is the sole blocker, and it is starved by the scan-overrun / poll-interval mismatch (§3).

## §3 — Why the probe never opens: the scan overruns the interval

**Measurement (bot.log.1, 00:40:29–00:51:41 UTC, 672s, 45,560 strategy-evaluation lines):**
- Gaps >3s between consecutive evaluation lines (the idle windows between scans): **9 gaps, 4.1–6.2s** (values: 4.1, 6.2, 5.7, 5.9, 4.8, 4.3, 4.7, 4.4, 4.8). Max gap 6.2s.
- Bursts (evaluation lines <3s apart, i.e. scans, possibly merged when the sleep between them is ~1s): 10 bursts, durations 21.5–112.2s, mean 62.7s.
- Cross-check via scan volume: 45,560 lines / 2,310 lines per scan (heartbeat `last_cycle.scanned`) ≈ **19.7 scans in 672s** → average cycle **~34s**. Since the scan overruns the 15s interval, `sleep_time = max(1, 15 − elapsed)` is floored at **1s**, so the scan itself takes **~33s**.
- Idle fraction: the 9 gaps >3s sum to ~46s; the remaining ~10 sleeps are ~1s each (~10s) → total idle ≈ **56s in 672s ≈ 8%**. The daemon is in a scan **~92% of the time**.
- Heartbeat cross-check: scan_count 459 at 00:59:31Z; daemon started 22:04:57 UTC → 10,474s / 459 scans ≈ **22.8s per scan** (a lower bound — the heartbeat file is flushed by the pulse thread and lags the live count; the burst analysis above is the direct measurement).

**The arithmetic of the starvation:**
- One loop poll samples the probe once. P(landing in an idle window) ≈ idle fraction ≈ **8%**.
- 3 polls (00:20, 00:35, 00:50): P(all three miss) = 0.92³ ≈ **78%**.
- 11 polls since the 22:04:57 UTC restart: P(all miss) = 0.92¹¹ ≈ **40%**.
- Nov 29: ~96 polls × 8% ≈ **~8 expected hits**, but the cap (4/day) stopped it at 4 — exactly the 4 trials observed. The Nov 29 pattern is *consistent* with an 8% probe hit rate, not with a healthy loop.
- Nov 30 by 00:57 UTC: ~3 polls × 8% ≈ **0.24 expected trials** — 0 observed is the most likely outcome. The loop is not broken; it is starved by a low-probability probe.

**The design defect:** a point-in-time probe (`not _scan_in_progress`) checked once per 15-min poll, against a daemon that is almost never idle, means trials almost never run. The loop's poll interval (900s) is **26× longer** than the daemon's scan cycle (~34s), so it samples the probe at a random phase and usually misses the short idle window. The fix must make the loop sample the probe often enough to catch an idle window — see §4.

**Separate operational finding (not part of this fix):** the daemon's scan takes ~33s against a 15s scan interval, so the daemon is perpetually behind (sleep floored at 1s, ~92% scan duty). Whether the scan should be faster or the interval longer (`SCAN_INTERVAL_SECONDS`) is a coordinator/owner decision — it changes trading behaviour. The loop-side fix below works around it without touching trading.

## §4 — The fix: poll every 60s (bounds.py)

**File:** `Stratex/self_experiments/bounds.py` — `DEFAULT_POLL_SECONDS` 900.0 → **60.0**, with a comment recording the live evidence and the reasoning. Also corrects the starvation-breaker comment, which claimed the load gate "never opens" and "no trial has run since arming on 2026-11-20" — both now known wrong (load1 drops below 1.4 in the early-morning hours; 4 trials ran Nov 29). The comment now records that the load gate is *not* the persistent blocker and the probe is.

- `run_forever(poll_seconds=...)` defaults to `bounds.DEFAULT_POLL_SECONDS`, so the change reaches the daemon thread (started by `daemon_wiring.start()` → `start_if_enabled`) with no other code change.
- **Why 60s:** it samples the probe ~15x more often; expected time to catch an idle window is 60s / 0.08 ≈ **12.5 min**, well within the hours-long early-morning low-load window. Within an hour, P(at least one hit) = 1 − 0.92⁶⁰ ≈ **99%**. The daily cap (4) still bounds the trials; the judgement bars, the load gate, and the breaker are unchanged. A skipped cycle is cheap (a flag read + load averages) and the extra skip logs are negligible (~60 lines/hour).
- **Alternatives considered and not taken:** (a) making `run_one_cycle` wait for an idle window (more code, changes cycle semantics to block); (b) increasing `SCAN_INTERVAL_SECONDS` (changes trading behaviour — coordinator/owner decision); (c) weakening the probe (defeats its purpose — it exists to keep trials out of the daemon's scans). The 60s poll is the minimal, safest fix that addresses the root cause.

## §5 — What live proof now requires

- After the fix is merged and deployed (CD) and the daemon restarts with it, the live proof is: **the counter advances past 4011 with a newly judged trial in `experiments.jsonl`**, and bot.log shows the trial line (`self-experiment trial N ran via load_gate`) — not just skip lines.
- **How to read the proof correctly this time:** bot.log rotates every ~10 min, so a "0 self-experiment lines" read of the *current* file proves nothing — grep the **backups** (`bot.log.1` … `bot.log.5`) as well, and check the counter/ledger (the ground truth) rather than only the current log file. A trial should land within ~12 min (expected) of the first poll after the early-morning low-load window opens; if 0 trials have run by ~06:00 IST the morning after the deploy, the probe is still the blocker and this diagnosis must be revisited again.
- **Not proof:** the daemon being alive, the fix being in the live code, or skip lines appearing — all of those were already true while 0 trials ran.

## §6 — Tests (local, first-hand)

New suite `Stratex/tests/test_str_exp_007_probe_poll.py` — **4/4 pass** (`python -m pytest tests/test_str_exp_007_probe_poll.py -v`, venv `~/workspace/venvs/muse14-voi046`, pytest 9.2.0):
1. `test_poll_interval_is_60_seconds` — pins `DEFAULT_POLL_SECONDS == 60.0` (regression guard).
2. `test_run_forever_default_poll_is_60_seconds` — pins the daemon thread's default poll (via `inspect.signature`) at 60.0, so the fix reaches the live thread.
3. `test_loop_recovers_when_probe_opens` — a probe False for 11 polls then True: the first 11 cycles skip `work_in_progress`, the 12th runs via `load_gate` (trial 3980). Proves the probe is the gate and the loop recovers when it opens.
4. `test_frequent_polling_catches_rare_idle_window` — a probe True every 12th call (~8%, the production pattern): the loop runs a trial by the 12th poll. Proves frequent polling catches a rare idle window.

Regression: `test_exp001_self_experiments.py` + `test_str_exp_006_starvation_breaker.py` + `test_exp004_daemon_wiring.py` + the new suite = **67 passed, 6 failed**. The 6 failures are **pre-existing and environmental, not caused by this change**: all 6 are `ModuleNotFoundError: No module named 'pandas'` (from `strategies/strategy_registry.py:22`) in this local venv, and they fail identically (6 failed, same tests) on the clean `origin/main` code with my changes stashed. The breaker suite (which pins the frozen bars and the breaker) passes in full. CI (which has pandas) is the authority for those 6.

## §7 — What was NOT done (constraints held)

- No deploy, no restart, no enable, no code change on the live server. All live probes were read-only (`run_shell`, server 4, clearance 7200564540).
- No credentials read, printed, logged, or stored.
- No PR opened. The fix is on branch `muse14/task-stratex-revisit` (base `5361e790`); the parent verifies first.
- No board hunk, no live-board touch. No hub post from this subagent (the parent reports).
- The 22:04:57 UTC restart (the deploy restart for PR #2507, ~2h after the merge) was **not** fully attributed: the journal around it was not read (wide journal greps time out at the 120s bridge limit; narrow windows were not attempted in the time available). The restart is consistent with the CD deploy (daemon_wiring.py mtime 22:04:41 UTC, 16s before the restart; `.pyc` 22:05:15 UTC), but whether it was CD or another actor (e.g. TP4's REL-003 repair) is **not established** — an open question for the parent/coordinator, not assumed.

— Muse 14
