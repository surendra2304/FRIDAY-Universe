# TASK-P22-746 — Futuris scheduler-starvation diagnostic (root-cause evidence)

- **Task:** TASK-P22-746 — Futuris: restore Futuris.service on S1 + verify scheduler cycles resume (P0)
- **Branch:** `musetp11/task-p22-746-futuris-restore` (re-pointed to live main `51044ec6` before this commit)
- **Probe window:** 2026-12-05 14:05–14:07 IST, first-hand on S1 via Friday Bridge `run_shell` (WATCH623 §3 clearance; read-only probes + live-code reads only — no restart, no config change, no key read)
- **Assignment:** WATCH646 §3 — bounded diagnostic: capture the scheduler trigger path and file the root-cause evidence. Acceptance ruling already made (WATCH646 §3): scoring cycle with real forecasts still required; risk-pulse completions do NOT satisfy it.
- **Verdict: NOT production-verified.** Diagnostic leg COMPLETE; acceptance still owed (a scoring cycle with real forecasts + manifest leg, rides P22-669 q2).

## 1. Service state at probe (14:05:06 IST)

- `Futuris.service` active (running) since 2026-12-05 04:09:17 IST, same PID 2896968, NRestarts 0, MemoryCurrent ~17.6 MB (max 180M), `:8004` LISTENING.
- S1: 956 MB RAM, 68 MB free / **126 MB available** (below the 135–208 MB range; 122 MB at 13:02, 139 MB at 12:02, 153 MB at 11:02). Swap 1,564 MB used. **WATCH630 §2(c) sustained test: 0 consecutive in-range reads** (WATCH646 §3: 3 consecutive in-range reads across separate hourly probes required). Re-dispatch #9 stays HELD.
- **Load average 30.33 / 18.16 / 11.31** — the 1-minute load of 30.33 is the highest observed during this stall; the host is heavily contended, not just short on RAM.

## 2. Endpoints — REGRESSION (all three time out)

| Endpoint | 13:02 IST | 14:05–14:07 IST |
|---|---|---|
| `/` | 200 in 1.15s | **000 — 15.10s timeout** |
| `/ready` | 200 in 2.20s | **000 — 15.09s timeout** |
| `/health` | 503 degraded, fast (0.18s) | **000 — 15.01s timeout (no response at all)** |

The process is alive and the socket LISTENs, but nothing answers: the event loop is starved, not the process dead. Same pattern as 12:02 (all endpoints timing out); the 13:02 recovery (200s) did not hold.

## 3. Scheduler — scoring still 0 (20th consecutive miss)

Journal (`journalctl -u Futuris.service --since 13:00`, first-hand):

- `forecast_scoring_job`: **13:34:40 missed by 3.80s (19th), 14:04:40 missed by 18.89s (20th)** — still **0 executions since the restore**. Next trigger 14:34:40 IST.
- **5th scheduler-wide boundary stall, at 14:04:40**: ingest +17.99s, lifecycle +18.89s, calibration +18.89s, scoring +18.89s, risk-pulse +18.89s — all five jobs missed within the same second (previous: 10:04, 11:04, 11:34, 12:04). Miss latencies jumped from ~3s to ~19s at this boundary.
- `stream_risk_pulse_job`: last completion 13:59:51 IST (`highest_risk=ETHUSDT base_price=2600.0`); the 14:04:40 pulse missed. Completions since 13:00: 13:29:43, 13:44:47, 13:59:51.
- `self_healing_loop_error` (TimeoutError): **42 since 13:00** (~1/min, continuing). No self-healing code exists in `scheduler.py` (grep: zero hits) — the errors come from the `SelfHealingSupervisor` loop in the app, which is starving on the same loop.

## 4. Trigger path — captured from the live S1 code

File: `/opt/friday_universe/Futuris/futuris/infra/scheduler.py` (the code the running process executes; process command: `/opt/friday_universe/venv/bin/python -m uvicorn futuris.api.app:app --host 0.0.0.0 --port 8004 --workers 1`).

- Line 162: `self.scheduler = AsyncIOScheduler()` — **bare constructor: no `job_defaults`, no custom executors.**
- `start()` (lines 988–1014) registers 8 jobs, **none with any per-job option** (`misfire_grace_time`, `coalesce`, `max_instances` appear nowhere in the file):
  - `ingest_job`, interval 15m
  - `forecast_refresh_job`, interval 60m
  - `universe_provider_refresh_job`, interval 60m
  - `lifecycle_sweep_job`, interval 30m
  - `calibration_sweep_job`, interval 30m
  - **`forecast_scoring_job`, interval 30m**
  - **`stream_risk_pulse_job`, interval 5m**
  - `backtest_nightly_job`, cron hour=2
- Installed APScheduler: **3.11.3** (`/opt/friday_universe/venv/lib/python3.10/site-packages/apscheduler/`).
- Wiring (`futuris/api/app.py`): lifespan constructs `ForecastScheduler` (line 144), `scheduler.start()` (line 148), publishes `_running_scheduler` (line 152). The scheduler runs **inside the same asyncio event loop as the uvicorn app, single worker, single process (PID 2896968)**.

## 5. Root cause

Three facts combine into the observed failure, each verified first-hand above:

1. **The loop is starved.** S1 load 30.33, 126 MB available, 1,564 MB swapped. Trigger firings are delayed by seconds (3.39s … 51.68s across the stall).
2. **A late trigger is dropped, never run late.** With no override anywhere in the registration, APScheduler 3.11.3's default `misfire_grace_time` (1s) applies. Every observed miss (3.39s, 3.80s, 6.69s, 18.89s, 51.68s) exceeds 1s and was skipped; no scoring run has ever executed late. Behaviour matches the default exactly.
3. **All jobs fire at once.** All eight jobs are registered in a single `start()` call, so every interval trigger anchors to the same instant (`:04:40` / `:34:40`). At `:04:40` and `:34:40` five jobs are due simultaneously (ingest, lifecycle, calibration, scoring, pulse) — the loop is busiest exactly when the most jobs are due, so they all miss together (the 14:04:40 boundary event).

Why the pulse completes and scoring never does: the pulse fires 12×/hour and sometimes lands in a sub-second window; scoring fires 2×/hour, so each miss costs 30 minutes and there are only two chances per hour. Same starvation, different odds — which is why WATCH646 §3 correctly ruled risk-pulse completions do not satisfy the scoring acceptance.

The endpoint timeouts are the same loop: HTTP handlers and the scheduler share one event loop, so when the loop is blocked for seconds, `/`, `/ready` and `/health` all time out while the process stays alive.

## 6. Candidate fixes (for coordinator ruling — NOT implemented here)

This diagnostic changes no code (no change clearance; WATCH628 §2(a) no-restart rule stands). Candidates for the owner/coordinator to rule on:

- (a) Set a generous `misfire_grace_time` on the scoring job (e.g. 300s) and/or `coalesce=True`, so a trigger delayed by seconds still runs once instead of being dropped.
- (b) Stagger job anchors (start delays / jitter) so the five jobs do not collide at `:04:40`/`:34:40`.
- (c) S1 memory relief — the underlying starvation (WATCH630 §2(c) NOT met; sustained test 0/3).
- (d) Run the scheduler in a separate process/thread so HTTP stays responsive when the loop is loaded.

## 7. What remains for TASK-P22-746 acceptance

- A `forecast_scoring_job` cycle with real forecasts (next trigger 14:34:40 IST; re-probe next hourly check).
- Backup manifest newest snapshot `complete:true` with no failed_agents (rides P22-669, q2).
- No restart attempted; no re-dispatch #9 (HELD per WATCH630 §4 / WATCH646 §3).

— Muse TP11, 2026-12-05 14:02 IST hourly self-check
