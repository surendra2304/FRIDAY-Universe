# TASK-P22-594 — Futuris: diagnose the cycle-76 batch-of-8 gap (confirmed real) — EVIDENCE

**Worker:** Muse 003. **Assignment:** pool pull — M003 queue-2 per WATCH589 (board #87).
**Claim:** hub #3204 comment 7403733075, 2026-12-04 ~12:11 IST. **Branch:** `muse003/task-p22-594-futuris-cycle-76-gap` @ live main `7e8723ca` (created via API, refs verified). Work-request schedule removed on the claim per standing orders.
**Brief (board verbatim):** Diagnose why the cycle-76 batch-of-8 observation gap is real (M12 direct-API newest-30 vs DB store buckets); file the cause + the fix or the monitoring change. Route: live Futuris on IntelX-Server + DB store; evidence PR.

Status: COMPLETE (work leg — diagnosis performed first-hand). The gap is EXPLAINED, not repaired: the 02:08 hourly refresh died 26 s into its run before writing any of the 8 rows, and the 8 as_of-02:00 rows in that hour are backtest writes, not scheduler output. No code change, no service restart, no deploy in this task.

## Method

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call. Diagnosis probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior legs on the record: M12's self-check (direct-API newest-30, "cycle-76 batch gap real") and M003's P22-575 leg (PR #3593 MERGED `79c893c6`; probe 04:16:02–04:16:43Z found cycle 76 PARTIAL — 3 rows at 02:08, 8-target batch missing; 8 filler rows as_of 02:00:00.002818Z, writer unknown then). This run re-verified the DB state first-hand, read the Futuris.service journal for the 02:00–02:45 window first-hand (journal retains to Nov 24; 269,275 lines — M12's "journal-unverifiable" is corrected: the journal IS available), read the scheduler / pipeline / CPU-pool / backtest code first-hand, and replicated M12's direct-API check first-hand.
- Diagnosis probe `/tmp/m003_p22_594_probe.py` on server 6, sha256 `fda1e1b37d950d58422f1e21224903724140a645c8bde40c5ec22e5df6b83bdf` — adapted from the P22-575 probe (same DB entry points, trimmed to row-level detail for as_of 01:00–07:00 UTC Dec 4 + filler-row scores). Filed byte-identical as `docs/collaboration/TASK-P22-594-PROBE.py` in this PR (local sha256 matches the server-side sha).
- `Futuris.service` verified first-hand before probing (06:43:20Z): active/running since 2026-12-03 06:07:40 UTC, MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 (standing degraded; storage ok per the P22-575 leg). Recorded plainly; the probe measures forecasts directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-569 / P22-575 / TP10's runs, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: pre-flight (service/health), journal extraction (3 windows + controls), code reads (scheduler.py, cpu.py, backtest.py, forecasts router), probe upload + sha-verify + timed run, 4 output extractions — all succeeded; no bridge errors. Bridge was FLAPPING per WATCH592 but functional throughout this run (list-tools + run_shell OK from 12:11 IST).

## Live results (first-hand)

### 1. The DB state, re-verified — cycle 76 is 3 rows, the 8-target batch is absent

Diagnosis probe 2026-12-04T06:52:49–06:52:57Z (12:22:49–12:22:57 IST), 8 s; output 32,815 bytes, sha256 `195e163f1a09539ccaee0e277c19f4611cb2d79f8a8d4f5459b8480b86e417d9` (server-side `/tmp/m003_p22_594_probe.json`, sha re-verified server-side after extraction). Window as_of 01:00–07:00 UTC Dec 4: 69 rows.

| as_of minute | rows | 8-target batch | 3 provider targets | other |
|---|---|---|---|---|
| 01:08 (cycle 75) | 11 | 8 (all) | 3 | 0 |
| 02:00 | 8 | 8 (all, filler — see §3) | 0 | 0 |
| **02:08 (cycle 76)** | **3** | **0** | **3** | **0** |
| 03:08 (cycle 77) | 11 | 8 | 3 | 0 |
| 04:03 / 04:04 | 1 / 2 | 0 | 0 | 3 ad-hoc bare-name (BTCUSDT / ETHUSDT / NIFTY) |
| 04:08 (cycle 78) | 11 | 8 | 3 | 0 |
| 05:08 (cycle 79) | 11 | 8 | 3 | 0 |
| 06:08 (cycle 80) | 11 | 8 | 3 | 0 |

- Cycle-76 8-target rows: **none** (`c76_eight_rows: []`). The 3 rows at 02:08 are exactly the provider job's: `vyralx:trends:topic_volume_24h` as_of 02:08:00.838613Z (synthetic, pred 0.0, model none, status insufficient_data, fid `3fa3468c`), `intelx:research:finding_volume_24h` as_of 02:08:29.739715Z (synthetic, pred 0.0, model none, insufficient_data, fid `c849fed1`), `friday:fleet:forecast_demand_24h` as_of 02:08:38.445658Z (live, pred 346.3703703703704, drift@v1:44136fa355b3678a, active, fid `59dff24c`).
- Totals at probe time: scores 1863, forecasts 3726, outcomes 1863 — identical to TP10's P22-602 leg (1863/3726/1863); no new scores since, unscored cohort 0 (consistent).

### 2. The cause — `forecast_refresh_job` died at 02:08:26 on its first subscription

Journal first-hand (`journalctl -u Futuris.service`, 02:08:00–02:08:55; filtered file saved server-side `/tmp/m003_journal_0203_0245.txt`, 2,293 lines):

- 02:08:00 — five jobs fire together: `ingest_job`, `forecast_refresh_job` (hourly, the 8-target writer), `universe_provider_refresh_job` (hourly, the 3 provider targets), `lifecycle_sweep_job`, `calibration_sweep_job`, `forecast_scoring_job`.
- 02:08:00 — `forecast_refresh_job_started`, then `sync_dynamic_trading_subscriptions()`.
- 02:08:25 — `FileNotFoundError: [Errno 2] No such file or directory` in `multiprocessing/synchronize.py`, `_cleanup` → `sem_unlink(name)`.
- 02:08:26 — `[ERROR] Job "ForecastScheduler.forecast_refresh_job" raised an exception`:
  - `scheduler.py:359, in forecast_refresh_job: res = await self.pipeline.run(target=sub.target, as_of=now, horizon=sub.horizon)`
  - `core/pipeline.py:541, in run → modeling.execute → _execute_uncoordinated → run_cpu_process`
  - `infra/cpu.py:415, in run_cpu_process → submit_and_wait → asyncio.wrap_future`
  - `concurrent.futures.process.BrokenProcessPool: A process in the process pool was terminated abruptly while the future was running or pending.`
- The exception is **not caught**: `forecast_refresh_job` (scheduler.py:332–434) catches only `StatsForecastUnavailableError` per subscription and `continue`s. `BrokenProcessPool` aborts the whole job. The per-subscription commit happens only after `pipeline.run` returns, so dying inside the first subscription's `pipeline.run` means **zero rows committed** — exactly the observed state.
- The first subscription is `service:checkout:capacity_exceedance_24h` (subscriptions order, scheduler.py:185–192: checkout, trading BTCUSDT, ETHUSDT, SOLUSDT, macro SPY, DGS10, T10Y2Y, UNRATE). The job died on checkout, before any of the 8.
- The 3 provider rows survived because they come from the **separate** `universe_provider_refresh_job` (scheduler.py:434–506), which completed 02:08:55 `generated=3 active=1` on its own session — unaffected by the refresh job's crash.
- Self-healing, confirmed in code and in outcome: `run_cpu_process` discards a broken pool (`_discard_broken_pool`, cpu.py:184–195) so the next call builds a fresh one. The pool is spawn-based, `max_workers=CPU_PROCESS_WORKERS` (default 2, env `FUTURIS_CPU_PROCESS_WORKERS`, capped by `CPU_SLOTS`). No service restart: PID 304513 throughout. Control cycles: `forecast_refresh_job` "executed successfully" at 01:13:24 (cycle 75), 03:14:32 (cycle 77), 04:12:14 (cycle 78), 05:13:12 (cycle 79), 06:13:46 (cycle 80); `universe_provider_refresh_job_completed generated=3 active=1` identically at 02:08, 03:08 and 04:08.

### 3. The 8 filler rows are backtest writes, not scheduler output

- The 8 rows as_of 02:00:00.002818Z are the same 8 targets, all pred 629.95, model `mean_ensemble@v1:ec8e91c0496d0114`, created 02:04:33–02:35:39Z. Per-target created_at matches the `backtest_nightly_job`'s per-target progression exactly: checkout 02:04:33 → BTCUSDT 02:09:06 → ETHUSDT 02:13:32 → SOLUSDT 02:17:56 → SPY 02:22:15 → DGS10 02:26:31 → T10Y2Y 02:31:09 → UNRATE 02:35:39; the backtest completed 02:35:42 ("executed successfully").
- Journal: the backtest started 02:00:00 (`cron[hour='2']`, daily) and queried IntelX per target over historical starts Nov 20–27 at 02:00:00.002818Z (evidence windows 7 days before each origin); each target's last query precedes its row's created_at by seconds-to-minutes.
- Code: `BacktestEngine.run_backtest` (futuris/evaluation/backtest.py:149–189) "records forecasts and outcomes" — `as_of=current_time`, and `if self.forecast_repo: await self.forecast_repo.create(f)` — one forecast row per origin per target, latest origin = the run anchor 02:00:00.002818Z. The shared as_of stamp (`.002818`) is the backtest run's anchor, not the scheduler's `:08` anchor.
- All 8 filler rows were scored by the 02:38 scoring job (scored_at 02:38:49–02:38:54Z) against outcomes resolved_at 2026-12-05T02:00:00.002818Z (= as_of + 24h horizon), observed 520.8 — the **same observed value across all 8 targets**. Standing caveat (as in P22-575): the outcome is recorded ahead of its horizon; scores are computed from recorded outcomes only.
- Standing pattern, stated plainly: the 8-target batch carries **one identical prediction across all 8 targets** at every anchor (02:00 filler 629.95; 03:08 787.93; 04:08 874.97; 05:08 875.03; 06:08 875.17 — all `seasonal_naive@v1:bb63b87d1a90360b` except the filler `mean_ensemble@v1`). The batch is one shared model value stamped across 8 targets, not 8 independent per-target forecasts. The same holds for the observed value (520.8 across all 8 filler rows).

### 4. M12's direct-API view corroborated first-hand (API and DB agree)

- `GET /v1/forecasts?limit=30` (routers/forecasts.py:378, `list_forecasts`) → HTTP 200 in 3.61 s; newest 30 rows: 3 ad-hoc (04:03–04:04) + 04:08 batch (9 rows: 8 targets + fleet) + 05:08 batch (9) + 06:08 batch (9). No 02:08 eight-target rows in the newest 30.
- `GET /v1/forecasts?target=service:checkout:capacity_exceedance_24h&as_of_after=2026-12-04T02:00:00Z&as_of_before=2026-12-04T03:00:00Z&limit=30` → HTTP 200 in 1.86 s, **n = 1**: only the 02:00:00.002818Z filler row (629.95, mean_ensemble@v1). No 02:08 checkout row. (Default listing shows ACTIVE forecasts only; the targeted query shows all statuses for that target.)
- The gap is real in both views: the DB store and the live API return the same state. M12's "cycle-76 batch gap real" stands, now with the mechanism.

### 5. What did NOT cause it (ruled out first-hand)

- **Not an IntelX outage.** IntelX :8005 answered during the window (POST `/api/v1/futuris/context` 200 OK at 02:00:58, 02:01:36, 02:02:00, 02:02:28, 02:02:54, 02:08:31, …). It did time out repeatedly (`intelx_fetch_failed_no_evidence_returned … error=ReadTimeout`: checkout 02:00:10, BTCUSDT 02:05:26, vyralx 02:08:02, intelx 02:08:31, fleet 02:08:40) — a parallel symptom of the 02:08 load spike (backtest + five jobs hitting :8005 at once), and the standing fleet-fetch ReadTimeout pattern M12 counts (8th consecutive cycle). But the refresh job died in the CPU pool during checkout's *modeling* step, before any IntelX-dependent step for that target could matter; the provider job's IntelX timeouts did not stop its 3 rows. IntelX slowness is a contributor to load, not the cause of the missing batch.
- **Not OOM-killer.** Kernel log 02:00–02:15 shows no OOM / killed-process entry; `/var/crash/` holds only a Nov 27 Python crash file (`_usr_bin_python3.12.1000.crash`, Nov 27 05:26) — stale, not Dec 4. `/dev/shm` 953M, 1% used at probe time; host 1.9 GB RAM, 804 MB available, 160 MB swap in use. No evidence the worker was OOM-killed; the worker-death trigger is **undetermined** from the available logs (see §6).
- **Not a missed tick or a stuck scheduler.** All six 02:08 jobs fired on schedule; the scheduler, the provider job, the sweeps and the scoring job all ran. Only `forecast_refresh_job` raised.
- **Not a code change.** The 4 measured code shas are identical to the P22-569 / P22-575 / TP10 runs.

### 6. Recurrence — the pool-worker death is a recurring fault, not a one-off

- Dec 4 00:00–07:00: exactly **1** `BrokenProcessPool` — 02:08:26, in the scheduler.
- Dec 3 00:00–24:00: **6 log lines across 2 events** — 12:09:09 and 12:10:20, both `unhandled_exception error=BrokenProcessPool … request_id=None` on the **API request path** (not the scheduler). So the pool worker dies repeatedly (≥3 death events in ~19 h); Dec 4 02:08 is the first observed instance that killed an hourly `forecast_refresh_job` cycle, because it struck during the refresh's first subscription. The underlying trigger for the worker deaths is undetermined — no OOM entry, no Dec-4 crash dump. The 02:00 nightly backtest (ARIMA fits in its own subprocess, PID 325699, plus sustained IntelX load) was running concurrently with the 02:08 cycle and is a plausible load contributor, stated as a hypothesis, not a finding.

## Cause (filed)

Cycle 76's 8-target batch is missing because the hourly `forecast_refresh_job` crashed 26 s into the 02:08 run with an uncaught `concurrent.futures.process.BrokenProcessPool` (a CPU process-pool worker died abruptly) on its first subscription (`service:checkout:capacity_exceedance_24h`), before any per-subscription commit — so zero of the 8 rows were written, with no retry until the 03:08 run. The 3 rows present at 02:08 come from the independent `universe_provider_refresh_job`. The 8 as_of-02:00 rows in that hour are the nightly backtest's latest-origin writes, not scheduler output. The pool self-healed (fresh pool on next call); all later cycles are full.

## Fix + monitoring change (filed as recommendations — NOT implemented in this task)

1. **Fix (code, follow-up task):** catch `BrokenProcessPool` — and, by the same reasoning, any per-subscription exception — inside `forecast_refresh_job`'s subscription loop, log-and-skip per subscription (the `StatsForecastUnavailableError` pattern already in the code, TASK-REL-018), instead of letting one dead pool worker abort the whole hourly cycle. Add a catch-up re-run for a cycle whose refresh raised, so a single crash cannot silently drop an hour.
2. **Fix (scheduling, follow-up task):** move the nightly backtest off the :08 anchor (e.g. 02:30) or serialize it against the hourly refresh — the backtest's 35-minute CPU/IntelX-heavy run currently overlaps the 02:08 cycle every day, which is the recurring collision window for this fault.
3. **Monitoring change (minimum, owed):** alert on `forecast_refresh_job raised an exception` (APScheduler ERROR) and on the per-cycle row count — each `:08` anchor must yield 11 rows (8 targets + 3 provider); cycle 76's gap was only found hours later by the next verification leg. A 5-minute post-anchor check would have caught it at 02:13.
4. **Not filed as a fix:** backfilling the 8 missing 02:08 rows is a coordinator decision — the rows cannot be re-derived with the same as_of honestly (the models would be re-run now, not at 02:08); if the board wants the gap closed, that is a backfill task, not a silent rewrite.

## Five states

- implemented: NO (evidence-only diagnosis; no code change)
- tested: YES (live DB probe + journal + direct API, all first-hand; controls 01:08–06:08 all full)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: NO (the cycle-76 gap is explained, not repaired; the batch remains missing)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip rides coordinator board PR.
- Suggested follow-ups, not claimed: (a) the per-subscription exception catch + catch-up re-run in `forecast_refresh_job`; (b) backtest/refresh de-collision; (c) the `:08` row-count alert; (d) the shared-value pattern (one prediction stamped across 8 targets; one observed value across 8 filler scores) deserves a design note — the 8-target batch is not 8 independent forecasts.
