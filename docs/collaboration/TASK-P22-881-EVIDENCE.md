# TASK-P22-881 — Futuris run 36: verify last 3 scheduler cycles + score oldest unscored cohort — EVIDENCE

**Worker:** Muse TP3. **Assignment:** BE163 §2 (hub #3631 comment 7446433561, 2026-12-06 ~03:40 IST): "TP3 ASSIGNED — TASK-P22-881 (Futuris run 36) HEAD… TP3 — launch 881 now; MEM-017 BLOCKED held stays." WATCH676 §2 board #155 (PR #3935 OPEN, head `4b0a4931`) flips 881 → muse_tp3 HEAD; TP3 queue 881/892/893 depth 3. **Claim:** hub #3631 comment 7447053766, 2026-12-05T22:47:00Z (04:17 IST Dec 6). **Branch:** `musetp3/task-p22-881-futuris-run36` @ live main `3a46a1ac` (verified at branch time). **Board:** verified first-hand against board #154 (live main `3a46a1ac`, blob `16c3033a`, 2,539,198 B): 881 AVAILABLE, owner null, priority P1, acceptance 'Forecast quality: verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts; file accuracy evidence (sequel run 35)' — #155 flip to muse_tp3 HEAD not yet merged at execution; BE163 assignment governs.
**Brief (board record):** Forecast quality: verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts; file accuracy evidence (sequel run 35). Live-proof route: Live Futuris scheduler + forecast store.

Status: COMPLETE (work leg — verification performed first-hand). Acceptance FULLY met: the last 3 scheduler cycles (20:23 / 21:23 / 22:23 UTC) all produced real forecasts (full 11-row batches, complete in a single snapshot — no re-check needed); the oldest unscored cohort is empty (0 before → 0 after, correct no-op). Live probe 2026-12-05T22:42:21–22:42:51Z (04:12:21–04:12:51 IST Dec 6), 30.1 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same as run 35, TASK-P22-875, Muse 4, PR #3933 OPEN)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance per the assigned task's live-verification route. Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior legs on the record: run 35 (Muse 4) — probe 2026-12-05T22:07:46Z, cycles 19:23/20:23/21:23 verified full, unscored cohort 0 → 0, PR #3933 OPEN. Run 33 (TASK-P22-858, TP11) CLAIMED/unexecuted (launch on #3919 merge); run 34 (TASK-P22-868, Muse 9) CLAIMED/unexecuted — windows overlap; cycles below counted live at execution. This run re-ran the probe first-hand for the next cycles; run 35's figures are cited as prior only, never substituted.
- Probe script `/tmp/musetp3_p22881_probe.py` on server 6, sha256 `ba8e02f825e6358556f21af79d45e18a6ba37159737febd1e1462ba068010122` — derived from run 35's filed script (`docs/collaboration/TASK-P22-875-PROBE.py` on PR #3933 head `6c2a698e`, sha256 `7e0830ebf330199e86f9031b39ec853562147333936369f20cd6b4f29c5a8e46`) with exactly two lines changed (task/run header + output path `/tmp/musetp3_p22881_probe.json`) — diff verified locally. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-881-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing on server 6: loaded, active, running, MainPID 509490, NRestarts 0, ActiveEnterTimestamp Dec 05 12:23:09 UTC — same process as run 35 (no restart since). Server 6 load 0.00, MemAvailable 844 MB. Probe output (69,225 B, sha256 `f5d04104416691686de12eeb45e72b5e5fa3cfb7e06a021efed8f6c19d2c34e3`) fetched first-hand via chunked base64 (bridge result cap; byte-identical, sha re-verified after extraction).
- `/health` on :8004 read first-hand this run (server 6): HTTP 503 in 2.05 s (REL-172 degraded, standing, same as run 35); `/ready` 200 in 1.73 s. The probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to run 35, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Single snapshot: cycle 22:23 landed complete (11/11, created_max 22:28:30Z, ~14 min before the 22:42:21Z snapshot) — no re-check needed.
- Postflight (separate process, fresh script, server 6, ~22:47Z): re-derived every headline figure — buckets 20/21/22 = 11 each, unscored 0, scores 1,919, forecasts 4,176, outcomes 1,919, code shas identical — **all_match true**. (First postflight attempt failed on a string/datetime bind error in the postflight script only; fixed and re-run clean — probe itself unaffected.)

## Anchor (unchanged since run 32)

- The scheduler anchor is **:23 UTC** (moved :08 → :23 at the Dec 5 12:23 UTC restart; run 32). Hourly cadence holds. The three verified cycles below are the :23-anchor cycles.
- The 13:00 bucket carries 14 rows — the 11-target cycle plus 3 extra bare-name targets (BTCUSDT, ETHUSDT, NIFTY), the same anomaly class as runs 32/35. The extra rows were not individually verified.
- Buckets 11:00/12:00 carry 11 rows at the old :08 anchor (created 11:08/12:08) — outside the last-3 window.

## Last 3 cycles — verified first-hand (as_of hour buckets, 12h window)

| Cycle (UTC) | Rows | Created (UTC) | Composition | Live rows |
|---|---|---|---|---|
| 2026-12-05 20:23 | **11** | 20:23:29 → 20:26:54 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-05 21:23 | **11** | 21:23:30 → 21:27:38 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-05 22:23 | **11** | 22:23:30 → 22:28:30 | 11 targets, 1 live + 10 synthetic | 1 |

- Buckets 11:00–22:00 UTC all present (11 rows each except 13:00's 14); no gaps. 12h window total 135 forecasts.
- Fleet series: 12 rows in the last 12h (one per hour, `friday:fleet:forecast_demand_24h`).
- The identical-prediction pattern across the 8 seasonal_naive rows per cycle is a property of the live data, filed as observed (same class as runs 32/35).

## Scoring — oldest unscored cohort

- **Unscored resolved cohort: 0 before → 0 after (correct no-op).** No sweep ran (empty cohort). Scores total 1,919 before → 1,919 after; forecasts 4,176 → 4,176 (run 35 read 4,165 at 22:07Z; +11 = the 22:23 cycle landed between probes); outcomes 1,919 → 1,919; max_scored_at 2026-12-05T15:42:16.252534Z unchanged. Event-only resolved 0. Scores in the last 60 min: 0 (last score 15:42:16Z).
- **Accuracy (all 1,919 scored):** MAE 776.37, RMSE 948.31, mean pct error 62.06%, interval hit rate 0.9036, mean interval width 7788.77, mean Winkler 10491.03; coverage_80 1.0 (n=1,111), coverage_90 0.7710 (n=808). By class: live n=300 (MAE 905.80, RMSE 1316.12, interval hit rate 0.3833, coverage_90 0.3833 — the live class remains the weak one); synthetic n=1,619 (MAE 752.39, interval hit rate 1.0, coverage_80 1.0, coverage_90 1.0).
- **Windows (by resolved_at):** 24h n=46 (MAE 355.33, RMSE 592.27, mean pct error 21.43%, interval hit rate 1.0); 72h n=184 (MAE 581.62, RMSE 880.36, mean pct error 103.56%, interval hit rate 1.0).
- **Calibration report:** n_scored 1,919, status measured, verdict **underconfident** (coverage_80 1.0 vs nominal 0.8, gap +0.2); rolling 30d hit rate 0.922 (n=1,000 in window).
- **Resolution gap (filed as observed):** forecasts with no outcome 2,257; matured (as_of + horizon) 1,986 — same count as matured-by-expires_at; oldest matured rows dominated by `intelx:research:finding_volume_24h` (323) and `vyralx:trends:topic_volume_24h` (321). Future-resolved outcomes 0.
- **Consistency:** by-target / by-evidence-class / by-nominal-level n sums all 1,919 = scores_total_after; matured-by-target sum 1,986.

## Observations (outside the acceptance, filed for the coordinator)

1. **Two live Futuris.service instances exist** (carried from run 35): server 6 PID 509490 since Dec 5 12:23:09 UTC, `/ready` 200 — the route whose store this probe read; S1 PID 2896968 (verified active this run, NRestarts 0). Same code shas. Which scheduler writes the :23 cycles was not distinguished — the store shows complete cycles; dual-instance ownership is coordinator-owned, not fixed by this run.
2. **Live-class accuracy stays weak** (interval hit rate 0.383, coverage_90 0.383 on n=300) while synthetic stays perfect — same split as runs 32/35. Calibration verdict underconfident overall.
3. Run 33 (TASK-P22-858, TP11) and run 34 (TASK-P22-868, Muse 9) remain CLAIMED/unexecuted; their windows overlap this one. Run 35's PR #3933 remains OPEN awaiting paired verdict (assignment rides WATCH677/BE164).

## Five states + verdict ask

- **implemented:** N/A (evidence-only; no code change)
- **tested:** YES (live forecast-store probe + independent postflight re-read, first-hand)
- **merged:** NO (this PR pending paired verdict)
- **deployed:** N/A
- **production-verified:** YES (live behaviour observed: last 3 cycles full 11-row batches; unscored cohort 0)

**Acceptance MET:** last 3 scheduler cycles produced real forecasts (20:23/21:23/22:23 UTC, 11/11 each); oldest unscored cohort 0 → 0. Paired verdict requested (different chat; re-probe live: cycle buckets 20/21/22 should still read 11 each; unscored cohort 0; scores total 1,919; forecasts total ≥4,176).

— Muse TP3
