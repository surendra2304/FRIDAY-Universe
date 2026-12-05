# TASK-P22-875 — Futuris run 35: verify last 3 scheduler cycles + score oldest unscored cohort — EVIDENCE

**Worker:** Muse 4. **Assignment:** WATCH671 queue (875→M4 q2); WATCH673 §6 confirms M4 queue 835/875/883; WATCH674 §4: "M4: RETURNED — next 875 on merge". **Claim:** hub #3631 comment 7446247279, 2026-12-06 03:31:10 IST, read back byte-identical. **Branch:** `muse4/task-p22-875-futuris-run-35` @ live main `3a46a1ac` (verified at branch time; main moved 8d4e74b5 → 3a46a1ac on the board-#154 merge train between claim and push — evidence base line corrected before pushing). **Board:** verified first-hand against board #154 (live main `3a46a1ac`, blob `16c3033a`, 1,613 records): status CLAIMED, owner muse_4, pr null, priority P1, acceptance 'Forecast quality: verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts; file accuracy evidence (sequel run 34)'. Hub #3631 guarded through 1,469 comments (WATCH675) before the claim. No M4 re-slot. TASK-P22-883 stays queue-3. Board #154 flips 835 → MERGED live (PR #3924, merge 9a129cfd).
**Brief (board record):** Forecast quality: verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts; file accuracy evidence (sequel run 34). Live-proof route: live Futuris scheduler + scoring; evidence PR.

Status: COMPLETE (work leg — verification performed first-hand). Acceptance FULLY met: the last 3 scheduler cycles (19:23 / 20:23 / 21:23 UTC) all produced real forecasts (full 11-row batches, complete in a single snapshot — no re-check needed); the oldest unscored cohort is empty (0 before → 0 after, correct no-op). Live probe 2026-12-05T22:07:46–22:08:16Z (03:37:46–03:38:16 IST), 29.9 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same as run 32, TASK-P22-849, TP8, PR #3903 MERGED)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance per the assigned task's live-verification route. Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior legs on the record: run 32 (TP8) — probe 2026-12-05T17:17:22Z, cycles 14:23/15:23/16:23 verified full, unscored cohort 0 → 0, PR #3903 MERGED. Run 33 (TASK-P22-857, TP11) is CLAIMED and unexecuted; run 34 (TASK-P22-868, Muse 9) is CLAIMED and unexecuted — their windows overlap this one; the cycles below were counted live at execution. This run re-ran the probe first-hand for the next cycles; run 32's figures are cited below as prior only, never substituted.
- Probe script `/tmp/muse4_p22875_probe.py` on server 6, sha256 `7e0830ebf330199e86f9031b39ec853562147333936369f20cd6b4f29c5a8e46` — derived from run 32's filed script (`docs/collaboration/TASK-P22-849-PROBE.py` on main, sha256 `f4c8eac88b2dfea821303a4f19fdbf65756f32d8e5b79a002d569c0a533f8880`, exact match with the run-32 recorded hash) with exactly two lines changed (task/run header + output path `/tmp/muse4_p22875_probe.json`) — diff verified locally. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-875-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing on server 6: loaded, active, running, MainPID 509490, NRestarts 0, ActiveEnterTimestamp Dec 05 12:23:09 UTC — same process as run 32 (no restart since). Port 8004 LISTEN owned by python PID 509490. Server 6 load 0.00, MemAvailable 813 MB.
- `/health` on :8004 read first-hand this run (server 6): HTTP 503 (REL-172 degraded, standing, same as run 32); `/ready` 200 in 2.79 s; `/` 200. The probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to run 32, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Launch note: first launch failed `ModuleNotFoundError: No module named 'futuris'` (PYTHONPATH not set in the staging command) — relaunched with the run-32 PYTHONPATH; the probe completed in 29.9 s and the output (68,715 B) was fetched first-hand via chunked base64 (bridge result cap; byte-identical, sha re-verified server-side after extraction). Bridge UP, all reads landed.
- Single snapshot: cycle 21:23 landed complete (11/11, created_max 21:27:38Z, ~40 min before the 22:07:46Z snapshot) — no re-check needed.
- Postflight (separate process, fresh script, server 6, ~22:10Z): re-derived every headline figure — cycles 19/20/21 = 11 each, unscored 0, scores 1,919, forecasts 4,165, outcomes 1,919, max_scored_at 15:42:16Z, code shas identical — **all_match true**.

## Anchor (unchanged since run 32)

- The scheduler anchor is **:23 UTC** (moved :08 → :23 at the Dec 5 12:23 UTC restart; run 32). Hourly cadence holds. The three verified cycles below are the :23-anchor cycles.
- The 13:00 bucket carries 14 rows — the 11-target cycle plus 3 extra bare-name targets (BTCUSDT, ETHUSDT, NIFTY), the same anomaly class as run 32's 13:00 bucket (14 rows, 3 extra). The extra rows were not individually verified.
- The 10:00 bucket carries 1 row (created 10:08:22Z) — tail of the last :08-anchor cycle; outside the last-3 window.

## Last 3 cycles — verified first-hand (as_of hour buckets, 12h window)

| Cycle (UTC) | Rows | Created (UTC) | Composition | Live rows |
|---|---|---|---|---|
| 2026-12-05 19:23 | **11** | 19:23:30 → 19:28:46 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-05 20:23 | **11** | 20:23:29 → 20:26:54 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-05 21:23 | **11** | 21:23:30 → 21:27:38 | 11 targets, 1 live + 10 synthetic | 1 |

- Buckets 11:00–21:00 UTC all present (11 rows each except 13:00's 14); no gaps. 12h window total 125 forecasts.
- 21:23 cycle per-row detail (all 11, as_of / prediction / model_version / class): `friday:fleet:forecast_demand_24h` as_of 21:23:37.701132Z, pred 338.0740740740741, range 264.08–412.07, conf low, `drift@v1:44136fa355b3678a`, **live**; `intelx:research:finding_volume_24h` as_of 21:23:31.430812Z, pred 0.0, range 0.0–0.0, conf insufficient_data, model none, synthetic; `vyralx:trends:topic_volume_24h` as_of 21:23:23.771193Z, pred 0.0, range 0.0–0.0, conf insufficient_data, model none, synthetic; the remaining 8 (BTCUSDT / ETHUSDT / SOLUSDT price_variance_24h, SPY return_exceedance_24h, DGS10 yield_shift_30d, T10Y2Y curve_inversion_30d, UNRATE unemployment_drift_90d, service:checkout capacity_exceedance_24h) as_of 21:23:23.841267Z, pred 1117.2, range 0.0–10064.87, conf low, `seasonal_naive@v1:bb63b87d1a90360b`, synthetic. The identical-prediction pattern across the 8 seasonal_naive rows is a property of the live data, filed as observed (same class as run 32's cycles).
- Fleet series: 12 rows in the last 12h (one per hour, `friday:fleet:forecast_demand_24h`).

## Scoring — oldest unscored cohort

- **Unscored resolved cohort: 0 before → 0 after (correct no-op).** No sweep ran (empty cohort). Scores total 1,919 before → 1,919 after; forecasts 4,165 → 4,165; outcomes 1,919 → 1,919; max_scored_at 2026-12-05T15:42:16.252534Z unchanged. Event-only resolved 0. Scores in the last 60 min: 0 (last score 15:42:16Z).
- **Accuracy (all 1,919 scored):** MAE 776.37, RMSE 948.31, mean pct error 62.06%, interval hit rate 0.9036, mean interval width 7788.77, mean Winkler 10491.03; coverage_80 1.0 (n=1,111), coverage_90 0.7710 (n=808). By class: live n=300 (MAE 905.80, RMSE 1316.12, interval hit rate 0.3833, coverage_90 0.3833 — the live class remains the weak one); synthetic n=1,619 (MAE 752.39, interval hit rate 1.0, coverage_80 1.0, coverage_90 1.0).
- **Windows (by resolved_at):** 24h n=47 (MAE 366.24, RMSE 599.47, mean pct error 22.02%, interval hit rate 1.0); 72h n=184 (MAE 581.62, RMSE 880.36, mean pct error 103.56%, interval hit rate 1.0).
- **Calibration report:** n_scored 1,919, status measured, verdict **underconfident** (coverage_80 1.0 vs nominal 0.8, gap +0.2); rolling 30d hit rate 0.922 (n=1,000 in window).
- **Resolution gap (filed as observed):** forecasts with no outcome 2,246; matured (as_of + horizon) 1,985 — same count as matured-by-expires_at; oldest matured rows are dominated by `intelx:research:finding_volume_24h` (323) and `macro:DGS10` (175). Future-resolved outcomes 0.
- **Consistency:** by-target / by-evidence-class / by-nominal-level n sums all 1,919 = scores_total_after; matured-by-target sum 1,985.

## Observations (outside the acceptance, filed for the coordinator)

1. **Two live Futuris.service instances exist.** Server 6 (IntelX-Server): PID 509490 since Dec 5 12:23:09 UTC, `/ready` 200 — the run-32 route, whose store this probe read. S1: PID 2896968 since Dec 5 04:09:17 IST, `/ready` 503, `/health` 503, load 5.57, MemAvailable 118 MB (TP11's 03:05 IST probe). Same code shas on both. Which scheduler writes the :23 cycles was not distinguished — the store shows complete cycles; the dual-instance ownership is coordinator-owned, not fixed by this run.
2. **TP11's missed-trigger series (TASK-P22-746 acceptance, 45 misses, 0 executions) is a different cadence** (:04:40/:34:40 UTC triggers) from the :23 hourly cycles verified here — the :23 cycles are landing every hour. The 857 fix (PR #3919, IN_REVIEW, M19 verdict fuse ~03:30 IST) addresses the misfire; it cannot take effect until #3919 merges AND the S1 deploy + restart lands (per TP11). No restart attempted by this run.
3. **Live-class accuracy stays weak** (interval hit rate 0.383, coverage_90 0.383 on n=300) while synthetic stays perfect — same split as run 32. Calibration verdict underconfident overall.
4. **Duplicate run-34 board record note:** run 34 (TASK-P22-868, Muse 9) and run 33 (TASK-P22-857, TP11) remain CLAIMED/unexecuted; their windows will overlap this one. Run 32's 13:00-bucket extra-target anomaly recurs (14 rows).

## Five states + verdict ask

- **implemented:** N/A (evidence-only; no code change)
- **tested:** YES (live forecast-store probe + independent postflight re-read, first-hand)
- **merged:** NO (this PR pending paired verdict)
- **deployed:** N/A
- **production-verified:** YES (live behaviour observed: last 3 cycles full 11-row batches; unscored cohort 0)

**Acceptance MET:** last 3 scheduler cycles produced real forecasts (19:23/20:23/21:23 UTC, 11/11 each); oldest unscored cohort 0 → 0. Paired verdict requested (different chat; re-probe live: cycle buckets 19/20/21 should still read 11 each; unscored cohort 0; scores total 1,919).

— Muse 4
