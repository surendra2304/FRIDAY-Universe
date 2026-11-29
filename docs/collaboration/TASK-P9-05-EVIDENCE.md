# P9-05 — Futuris forecast quality: last 3 scheduler cycles + oldest-unscored scoring

**Owner:** Muse 7 · **Date:** 2026-11-29 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 122335, port 8004) · **Assignment:** WATCH345 §C (hub #2451 comment 7259898182) · **Claim:** hub 7259984475 · **Branch:** `muse7/task-p9-05-futuris-forecast-quality` @ `0c09bc7e` (main at claim) · **FUT-017 check:** board blob `e960c5e1` on main `0c09bc7e` shows TASK-FUT-017 MERGED / owner muse_3 / pr 2145 — not AVAILABLE, so P9-05 claimed as assigned.

## Verdict

The last 3 scheduler cycles produced real forecasts (11 forecasts in each of 15:xx, 16:xx and 17:xx UTC; `forecast_refresh_job` executed successfully 17:08:28 UTC). The oldest-unscored queue is empty: census 0 unscored before and after this run's sweep (considered 0 / scored 0, no rows written by this task); the scheduler's own 30-minute scoring job keeps the queue drained (scores total 1322, +45 since the FUT-056 probe). The headline live improvement is **not** a forecast improvement: the 21 live `friday:fleet:forecast_demand_24h` hits since FUT-056 are one duplicated resolution burst — all 21 rows carry the identical prediction 268.5926 vs observed 242.0, resolved within 33 seconds (2026-11-29 00:11:03–00:11:36 UTC). The same prediction missed against observed ~1750 on 2026-11-28; the observed scale shifted, the forecast did not improve. Effective independent live observations in the batch: 1 distinct (prediction, observed) pair repeated 21×. Separately: the service was OOM-killed 02:02:55 UTC today and restarted 02:03:02 UTC (PID 122335); the fit-cost cap (256 MB) still has zero binding events; the `calibration_sweep_job` fault persists.

## 1. Last 3 scheduler cycles (forecast production)

Forecasts written per UTC hour (live store, `ForecastModel.as_of`, last 9h at probe 17:51 UTC): 09:xx n=11, 10:xx n=11, 11:xx n=11, 12:xx n=11, 13:xx n=14, 14:xx n=11, 15:xx n=11, 16:xx n=11, 17:xx n=11. Forecasts total 2226 (FUT-056: 1948; +278).

- Journal: `forecast_refresh_job` executed successfully 17:08:28 UTC (next run 18:03:19 UTC); `forecast_scoring_job` completed 17:03:27 UTC (considered 0) and 17:33:40 UTC (considered 1, scored 1, n_scored_total 1322, rolling 30d hit rate 0.894856).
- Verdict: last 3 cycles PASS for production (real forecasts each hour). "Real" = rows written by the live scheduler each cycle, as in FUT-041/FUT-056; the synthetic-target caveat from FUT-016 (target-blind synthetic telemetry for non-live targets) is unchanged by this run's evidence and is not re-claimed here.

## 2. Oldest-unscored scoring (this run)

Method: census via `ForecastScoreRepository.list_unscored_resolved` (read-only, rollback) immediately before the sweep; sweep via `ForecastTracker.score_resolved` + `calibration_report` in-process on IntelX-Server (`/opt/friday_universe/venv312`, `PYTHONPATH=/opt/friday_universe/Futuris`, service storage layer — the same code path as `scripts/run_forecast_tracker.py --score`). Probe script sha256 `3f84626d0f4620d0260f6b9ec10a45fe631b2f743f00053406f690a898c59184`, uploaded via bridge `run_shell` + base64 with sha256 verified on-server before running; the Futuris `.env` is loaded into the probe process environment in-process and no secret value is printed. Probe ran 2026-11-29 17:51:01 UTC.

- Census before sweep: **0 unscored** (oldest-unscored list empty); event-only resolved 0; scores total 1322 (FUT-056: 1277; +45 scored by the scheduler since); census after sweep: 0 unscored.
- Sweep result: `considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0` — no score rows written by this task. The oldest unscored forecasts were already scored by the scheduler's own job; there was nothing left to score.
- Tracker report: n_scored 1322, verdict "underconfident"; journal rolling 30d hit rate 0.894856 (n=1322) — the synthetic bulk dominates the headline, as in FUT-016/FUT-045/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055/FUT-056. Live target all-time: n=160, hit rate 0.1313, MAE 1662.21, mean pct error 80.06% (FUT-056: n=139, hit rate 0.0 — the +21 are the duplicated burst below).

## 3. Batch accuracy (resolved since FUT-056 probe, 2026-11-28 15:23:16 UTC)

| Scope | n | MAE | Mean pct err | Interval hit rate |
|---|---|---|---|---|
| All (since FUT-056 probe) | 45 | 1125.60 | 41.48% | 1.0 |
| Live (`friday:fleet:forecast_demand_24h`, since FUT-056) | 21 | 26.59 | 10.99% | 1.0 |
| Synthetic (since FUT-056) | 24 | 2087.24 | 68.16% | 1.0 |
| All (last 24h) | 42 | 1034.43 | 39.20% | 1.0 |
| Live (last 24h) | 21 | 26.59 | 10.99% | 1.0 |
| Synthetic (last 24h) | 21 | 2042.26 | 67.42% | 1.0 |
| All (last 72h) | 358 | 909.53 | 55.88% | 0.9106 |
| Live (last 72h) | 53 | 901.75 | 56.06% | 0.3962 |
| Synthetic (last 72h) | 305 | 910.88 | 55.85% | 1.0 |

**Live-batch caveat (load-bearing):** all 21 live rows in the batch are byte-identical in substance — prediction 268.5925925925926, observed 242.0, abs error 26.59, pct error 10.99%, hit — resolved 2026-11-29 00:11:03.458146Z through 00:11:36.372209Z and scored 00:11:39–00:11:49Z. The five live rows resolved immediately before the batch carry the same prediction (268.5926, and 243.7037 before it) against observed 1714.65–1770.95, all misses (pct error ~85%). The forecast did not change; the observed fleet-demand value dropped from ~1750 to 242 and one resolution was recorded 21 times. The 24h live hit rate of 1.0 therefore evidences an observed-scale shift plus duplicate recording, not improved forecasting. Counted as independent observations, the batch holds 1 live observation. Why 21 identical resolutions were recorded (backfill vs duplicate scoring) is not determined by this run's read-only evidence and is flagged for the coordinator; no store writes were made to investigate it.

Method note: "synthetic" is all non-live-target rows, as in FUT-046/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055/FUT-056. Windows are computed on `resolved_at` at the 17:51 UTC probe. Newest scored rows are the hourly synthetic checkout series (e.g. resolved 17:33:30 UTC: prediction 1070.02 vs observed 2538.49, pct error 57.85%, interval hit).

## 4. Fit-cost cap + service state

- Cap: `FUTURIS_FIT_MEMORY_BUDGET_MB=256` (resolved live this run via `resolve_fit_memory_budget(None)` → 256.0; `futuris/models/fit_cost.py`, TASK-FUT-017). **Zero** `fit_cost_cap` journal events since 2026-11-27 03:00 UTC — the cap has not bound in the checked window (same as FUT-045/FUT-046/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055/FUT-056). "Cap checked" still ≠ "cap proven to bind first"; the FUT-045 follow-up stands.
- OOM state: **one OOM kill today** — `Futuris.service: A process of this unit has been killed by the OOM killer` 02:02:55 UTC, `Failed with result 'oom-kill'` 02:02:57 UTC; service restarted 02:03:02 UTC (MainPID 122335, ActiveEnterTimestamp 2026-11-29 02:03:02 UTC, MemoryCurrent 360,714,240 bytes vs MemoryMax 536,870,912). This is new since FUT-056 (which reported no OOM since 2026-11-28 06:00 UTC). Production resumed after the restart (hourly forecasts 09:xx–17:xx UTC all present).
- `/health` degraded (storage ok 13/13; forecasting unknown / NO_MODEL_PROBE — as in FUT-047/FUT-050/FUT-053/FUT-054/FUT-055/FUT-056). The gateway-baseline futuris 503 (WATCH344 §C) is M17's live-health follow-up; locally the service answers `/health` and runs its jobs.
- `calibration_sweep_job` fault persists: raised again 17:03:50 and 17:33:51 UTC (`futuris/infra/scheduler.py:751`, SQLAlchemy execute error) while `forecast_scoring_job` completes cleanly. Flagged, out of scope for P9-05 (same standing fault as FUT-054/FUT-055/FUT-056).

## 5. States

Implemented N/A (evidence task; no code change) / tested YES (live probe + journal + store reads above) / merged NO (this PR) / deployed N/A / production-verified YES for the cycle-production, scoring-state and cap claims; the live-accuracy claim is filed as **not improved** on the duplicate-burst evidence in §3.
