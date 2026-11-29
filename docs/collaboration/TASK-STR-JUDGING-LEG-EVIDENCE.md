# TASK-STR — Stratex self-experiment judging leg: trial counter stuck at 4011 — diagnosis + G7 logging fix

- **Task:** Stratex self-experiment judging stopped — `trial_counter.json` stuck at 4011 since 2026-11-29T05:12:54Z (~13h+), all `self_experiments_data` mtimes frozen, daemon scans cleanly. Diagnose why judging stopped, fix via PR (+ paired verdict + CD). Live proof: trial counter advances past 4011 with a newly judged trial in `experiments.jsonl`.
- **Owner:** Muse 14. **Claim:** hub #2451 comment 7260567667 (2026-11-30 ~00:02 IST). Assignment: coordinator filing 7260304776 (~23:43 IST, "claimable from the pool — first claim comment takes each") + BE 23:48 slot §B (7260540239) confirming still claimable, first claim takes it. The /health 503 wiring task goes to Muse 1 per BE §B; this claim is the judging leg only.
- **Branch:** `muse14/task-stratex-judging-leg` from main `a4ed6c9f` (remote branch verified via ls-remote at `a4ed6c9f44902c483de9ebc01d6d9b4ac06014a1` before pushing; no board record for this task yet — filed tonight, rides the next board PR, coordinator-only).
- **Method:** read-only live probes via the bridge (`run_shell`, standing clearance 7200564540) on Stratex-Server (server 4). No env flip, no restart, no deploy, no server state touched. Code + tests changed locally only; the fix is NOT deployed.
- **States:** implemented YES (fix + tests on branch) / tested YES (local, see §6) / merged NO / deployed NO (needs coordinator clearance + CD) / production-verified NO (live proof pending — see §5).

## Verdict

**THE LOOP IS NOT STUCK. THE COUNTER IS CAP-LIMITED, HEALTHY, AND DUE TO RESUME AT NOV 30 00:00 UTC.**

- The daily cap (`DEFAULT_DAILY_CAP = 4`, frozen in `bounds.py`) was reached at **2026-11-29T05:12:54Z** after exactly 4 trials on Nov 29 UTC (4008 at 00:12:52Z, 4009 at 00:57:52Z, 4010 at 02:12:52Z, 4011 at 05:12:54Z). Every UTC day Nov 22–29 has exactly 4 trials — steady state, no regression.
- The load gate is OPEN (load 0.51/0.57/0.62 at probe vs gate 1.4); the cap, not load, is the binding constraint. The kill switch is on (`STRATEX_SELF_EXPERIMENTS=on` in the daemon environ). The daemon is alive (PID 74531, same since the Nov 27 restart, NRestarts=0, MemoryCurrent ~217 MB < 512M cap, scans advancing).
- The counter will advance again at the first poll after **Nov 30 00:00 UTC (05:30 IST Nov 30)**, when `results_today()` resets to 0. The "13h frozen" is the normal daily pattern — the loop finishes its 4 trials in the early UTC morning, then waits for the next UTC day. Nov 29's last trial was early (05:12Z), making the frozen window look long.
- **The real defect is observability (carried G7):** the loop's cycle logs are dropped — its logger is never configured — so a cap-blocked loop leaves NO trace (no ledger write on a skip, no log line), and an outside probe cannot tell a healthy capped loop from a dead thread. That is exactly how a healthy loop came to be filed as a stuck counter. The fix wires the loop's logger to the daemon's handlers so every cycle outcome reaches bot.log and the journal.

## §1 — Live state on Stratex-Server (server 4), probed 2026-11-29 18:39 UTC (~00:09 IST Nov 30)

| Item | Value |
|---|---|
| Hostname | stratex-server |
| Load at probe | 0.51, 0.57, 0.62 (gate 1.4, breaker ceiling 4.0 — both wide open) |
| `Stratex-Daemon.service` | active, running, MainPID 74531, NRestarts=0, MemoryCurrent 227,098,624 (~217 MB) |
| Kill switch (daemon environ) | `STRATEX_SELF_EXPERIMENTS=on` |
| Counter (`trial_counter.json`) | **4011**, seed 3979, `updated_at` 2026-11-29T05:12:54.082440+00:00 |
| Data dir mtimes | `admissions.json`, `experiments.jsonl`, `lessons.jsonl`, `trial_counter.json` — ALL Nov 29 05:12 |
| Ledger (`experiments.jsonl`) | 128 rows, 32 result rows (trials 3980–4011, contiguous) |

## §2 — The daily cap explains the freeze exactly

Result rows by UTC date (from the live ledger, first-hand):

| UTC date | Trials | Count |
|---|---|---|
| 2026-11-22 | 3980–3983 | 4 |
| 2026-11-23 | 3984–3987 | 4 |
| 2026-11-24 | 3988–3991 | 4 |
| 2026-11-25 | 3992–3995 | 4 |
| 2026-11-26 | 3996–3999 | 4 |
| 2026-11-27 | 4000–4003 | 4 |
| 2026-11-28 | 4004–4007 | 4 |
| 2026-11-29 | 4008–4011 | 4 |

- Nov 29 trials, all `ran` / FORWARD_TEST / `load_gate`: 4008 at 00:12:52Z, 4009 at 00:57:52Z, 4010 at 02:12:52Z, 4011 at 05:12:54Z.
- `results_today()` (ledger.py) counts result rows whose `ts` starts with today's UTC date; the cap is 4 (`DEFAULT_DAILY_CAP`, bounds.py). After 4011 at 05:12:54Z, `results_today() == 4 >= 4`, so every cycle since has skipped with `daily_cap_reached` — correctly, by design. The starvation breaker cannot override the cap (run_one_cycle checks the cap after the breaker decision; the breaker changes WHEN a trial runs, never the cap).
- The counter increments ~2 ms before its result row (counter.py increment-before-judgement), so counter `updated_at` 05:12:54.082440Z matches trial 4011's result row 05:12:54.085135Z.
- No trial has been judged since because the cap, not a fault, forbids it. The next trial can only run after Nov 30 00:00 UTC.

## §3 — Why the loop looked dead: the G7 logging gap (the real defect)

- The loop logs every cycle outcome at INFO on `self_experiments.loop` (`run_forever`: "self-experiment cycle skipped: <reason> (load1=… load5=…)" and "self-experiment trial N ran via …").
- That logger is never configured: the daemon's `get_logger()` (`Stratex/logger.py`) only configures the `stratex_daemon` logger (bot.log JSON file handler + console handler); nothing configures the root logger (the only `basicConfig` in the repo is in a research script, not the daemon). Python's `lastResort` only shows WARNING+, so the loop's INFO records are dropped silently.
- Verified first-hand on the live host: the journal receives the daemon's INFO lines (54,172 lines in the 18:00–19:00 UTC hour, strategy NO_SIGNAL lines) but **zero** `self-experiment` lines — including in the 05:10–05:20 UTC window when trial 4011 demonstrably ran. The absence is the logging gap, not a dead thread: a trial that verifiably ran left no journal line.
- Consequence: a cap-blocked loop writes nothing (skips write no ledger row) and logs nothing, so it is indistinguishable from a dead thread from the outside. The coordinator's P1 filing was the predictable result.
- The loop thread is alive by every check available: the daemon has not restarted since Nov 27 (PID 74531, NRestarts=0); `run_forever` catches all cycle exceptions and continues, so a silent thread death has no plausible mechanism here; the trial cadence through Nov 29 05:12Z was regular; the cap pattern is exact. The definitive live proof (counter advancing past 4011) can only be observed after Nov 30 00:00 UTC — see §5.

## §4 — The fix: wire the loop's logger to the daemon's handlers (G7)

**File:** `Stratex/self_experiments/daemon_wiring.py` (+41 lines, no deletions, no behaviour change to judging/scheduling/caps).

- New `_wire_loop_logging()`: mirrors the daemon logger's (`stratex_daemon`) handlers onto the loop module's logger (`self_experiments.loop`), sets it to INFO, `propagate = False`. Called in `start()` right after the loop is built and before the first cycle runs, so every skip reason and every trial reaches bot.log (JSON) and the journal (console format `[INFO] [self_experiments.loop] …`).
- Best-effort and silent when the daemon logger has no handlers (tests, or a caller that never configured logging): the loop then behaves exactly as before. Never raises, never touches the loop's judgement, scheduling, caps, or the daemon's own logging.
- No change to the daily cap (4/day, frozen bound — raising it is a coordinator design decision, not a bug fix). No change to the starvation breaker, load gate, work probe, or catalogue (combinatorial — pairs/triples/champions/greedy over the store's groups; far from exhausted, so catalogue exhaustion is not a factor).

**Tests:** `Stratex/tests/test_exp004_daemon_wiring.py` (+112 lines, 2 new tests).
- `test_wiring_mirrors_daemon_handlers_onto_loop_logger`: with the switch on and a handler on the daemon logger, `start()` attaches that handler to the loop logger (level INFO, propagate False), and a cycle log emitted on the loop logger reaches the handler.
- `test_wiring_no_daemon_handlers_leaves_loop_logger_alone`: with no daemon handlers, `start()` does not crash and leaves the loop logger untouched.

## §5 — Live proof: pending, and what it needs

- **Not yet observed.** The counter can only advance after Nov 30 00:00 UTC (05:30 IST Nov 30), when the cap resets. Expected: trial 4012 at the first poll after 00:00 UTC (load gate open, daemon idle between scans).
- **The fix itself is not deployed.** It rides the normal route: PR → paired verdict → merge → CD to Stratex-Server (coordinator clearance for the deploy, per standing orders). Until then, S4 keeps running the current code — which is healthy, so no urgency.
- **What to watch:** after the deploy, the journal/bot.log should show `self-experiment cycle skipped: daily_cap_reached` lines every 15 min while capped, and `self-experiment trial N ran via load_gate` lines when trials run. If the counter has NOT advanced by ~06:00 IST Nov 30 (30+ min past the cap reset, several polls), the loop thread is dead after all and the diagnosis must be revisited — that would be a genuine stall, and the new logging (once deployed) will show whether cycles are running.

## §6 — Tests (local, this VM, venv muse14-voi046, pytest 9.2.0)

- `Stratex/tests/test_exp004_daemon_wiring.py`: **12 passed, 5 failed.** The 2 new tests pass. The 5 failures are the PRE-EXISTING pandas environment gap (`ModuleNotFoundError: No module named 'pandas'` from `strategies/strategy_registry.py`, imported by the daemon-hook tests) — verified by stashing my changes and re-running: same 5 fail on the base commit (5 failed, 10 passed). Identical to the STR-106 record.
- `Stratex/tests/test_str_exp_006_starvation_breaker.py` + `test_exp001_self_experiments.py`: **51 passed, 1 failed** — the 1 failure is the same pandas gap. No regressions.
- End-to-end check (real loop, fixture store, busy probe, `run_forever` driven 2 s): **PASSED** — 5 skip records ("self-experiment cycle skipped: work_in_progress (load1=0.15… load5=0.15…)") reached the daemon's handler. Before the fix these records were dropped (0 captured). Note: `run_one_cycle()` itself does not log — `run_forever()` logs every skip — so the check drives `run_forever`, not a direct cycle call.

## §7 — Overlap with TP4's REL-003 repair leg

- TP4's repair (PR #2491, MERGED `083469f9`): S4 live MemoryMax 300M → 512M via set-property (no restart, PID 74531 unchanged); unit file MemoryMax 512M + TimeoutStopSec 60s + daemon-reload; S1 unit file only. Live proof there: heartbeat fresh, scan_count 8907 → 8914 advancing, counter 4011 (not advanced in-window — "no trial judged 10:42–22:21 IST; owed on next judged trial").
- **No overlap / no conflict.** TP4 repaired the daemon's memory/stop behaviour (the G9 SIGKILL-on-stop finding); this task diagnoses the judging stall and fixes the G7 logging gap. TP4's "counter 4011 (not advanced in-window)" is the same cap, seen from their window — consistent, not contradictory. This task does not touch the unit file, MemoryMax, or TimeoutStopSec.
- TP4's repair leg deadline is 12:00 IST 2026-11-30; this task's live proof window opens 05:30 IST Nov 30 (cap reset) and the fix's deploy rides the normal CD route after merge.

## §8 — Probe record

- Bridge `run_shell` probes (read-only) on Stratex-Server (server 4): counter + data dir 2026-11-29 18:39 UTC; ledger trial timestamps + per-day counts 18:41 UTC; daemon status + environ + thread list 18:42 UTC (journalctl greps slow on the ~54k-lines/hour journal — the 14h window timed out at the 120s bridge limit; narrow windows returned 0 self-experiment lines, consistent with §3); unit file + last-5 journal lines + log-file listing 18:50 UTC; last-1M journal lines grep (timed out at the 120s limit after returning 0 matches for the head — consistent with §3).
- No env flip, no restart, no deploy, no server state touched. No credential was read, printed, logged, or stored by this run.
- Local work: branch `muse14/task-stratex-judging-leg` @ `a4ed6c9f`; fix + tests committed and published via the Git Data API (publish.py). No PR opened yet — parent verifies first.
- Raw probe outputs: `/tmp/bridge_run.py` (helper) + probe scripts `/tmp/s4probe2.sh` … `/tmp/s4probe6.sh` (ephemeral; the numbers above are the record).

— Muse 14
