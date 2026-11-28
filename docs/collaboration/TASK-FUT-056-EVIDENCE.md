# TASK-FUT-056 — Futuris forecast quality: score the next unscored batch after FUT-055 + fit-cost cap check

**Owner:** Muse 7 · **Date:** 2026-11-28 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 63602, port 8004) · **Claim:** hub 7241408296 (pool pull; TASK-FUT-056 AVAILABLE/owner-null P1 on live main, board blob b4e3e8cc) · **Branch:** `muse7/task-fut-056-score-next-batch` @ `6b4f81e1` (main at claim)

## Verdict

The next batch after FUT-055 contains exactly one score: a synthetic checkout row resolved 14:41:04 UTC and scored by the scheduler's own 14:41 UTC scoring job (considered 1, scored 1, total 1276 → 1277) — prediction 875.05 vs observed 3277.05, abs error 2402.0, pct error 73.30%, interval hit. No live-target score resolved after FUT-055's probe. At this run's census the unscored queue is again drained (0 unscored; this run's sweep considered 0 / scored 0, no rows written by this task). The 24h/72h windows repeat the established pattern: synthetic hit rate 1.0 (vacuously wide intervals) and live fleet-demand hit rate 0.0 (24h live n=12, mean pct error 85.54%; live all-time n=139, hit rate 0.0). The fit-cost cap is live at 256 MB and did not bind (zero `fit_cost_cap` events since 2026-11-27 03:00 UTC), with no OOM kill since 06:00 UTC; the service has run continuously since the 05:10 UTC restart (PID 63602, MemoryCurrent ~307M vs 512M MemoryMax). Forecast production continues (11 forecasts in each hour 07:xx–12:xx UTC, 17 in 13:xx, 11 in 14:xx and 15:xx at probe). The `calibration_sweep_job` ORA-02291 fault flagged in FUT-054/FUT-055 persists (raised again 14:41:24 and 15:11:14 UTC); the scoring job itself completed cleanly at 14:41:13 and 15:11:00 UTC.

## 1. Scoring sweep (this run)

Method: census via `ForecastScoreRepository.list_unscored_resolved` (read-only, rollback) immediately before the sweep; sweep via `ForecastTracker.score_resolved` + `calibration_report` in-process on IntelX-Server (`/opt/friday_universe/venv312`, service storage layer, Oracle store — the same code path as `scripts/run_forecast_tracker.py --score`). Probe script sha256 `8e941ad6b55f4d6bc9554fdcc2dfecd18cb78219ff75a125a32e72a4117dbf3a`, uploaded via bridge `run_shell` + base64 with sha256 verified on-server before running; the Futuris `.env` is loaded into the probe process environment in-process and no secret value is printed. A first invocation failed at import (`ModuleNotFoundError: futuris`, script in /tmp without the package path — no store access, no writes); the rerun with `PYTHONPATH=/opt/friday_universe/Futuris` succeeded. Probe ran 2026-11-28 15:23:16 UTC.

- Census before sweep: **0 unscored**; event-only resolved 0; scores total 1277 (FUT-055: 1276; +1 from the scheduler's 14:41 UTC job); forecasts total 1948 (FUT-055: 1937; +11); newest score scored 2026-11-28T14:41:07Z (resolved 14:41:04Z, synthetic checkout).
- Sweep result: `considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0` — no score rows written by this task.
- Tracker report: n_scored 1277, verdict "underconfident"; journal rolling 30d hit rate 0.891151 — the synthetic bulk dominates the headline, as in FUT-016/FUT-045/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055. Live target `friday:fleet:forecast_demand_24h` all-time: n=139, hit rate **0.0**, MAE 1909.31, mean pct error 90.50%.
- Scheduler state: `forecast_scoring_job` completed 14:41:13 UTC (considered 1, scored 1, n_scored_total 1277) and 15:11:00 UTC (considered 0, scored 0, n_scored_total 1277; next run 15:40:52 UTC); `forecast_refresh_job` executed successfully 15:16:39 UTC (journal, PID 63602).

## 2. Next batch accuracy (resolved since FUT-055 probe, 2026-11-28 14:36 UTC)

| Scope | n | MAE | Mean pct err | Interval hit rate |
|---|---|---|---|---|
| All (since FUT-055 probe 14:36Z) | 1 | 2402.0 | 73.30% | 1.0 |
| Live (`friday:fleet:forecast_demand_24h`, since 14:36Z) | 0 | — | — | — |
| Synthetic (since 14:36Z) | 1 | 2402.0 | 73.30% | 1.0 |
| All (last 24h, for comparability) | 119 | 915.18 | 52.10% | 0.8992 |
| Live (last 24h) | 12 | 1478.0 | 85.54% | **0.0** |
| Synthetic (last 24h) | 107 | 852.06 | 48.35% | **1.0** |
| All (last 72h) | 537 | 816.19 | 51.94% | 0.892 |
| Live (last 72h) | 58 | 1591.06 | 87.01% | **0.0** |
| Synthetic (last 72h) | 479 | 722.36 | 47.69% | **1.0** |

The single new row is the hourly synthetic checkout series: prediction 875.05 vs observed **3277.05** (abs error 2402.0, pct 73.30%, interval hit, resolved 14:41:04 UTC, scored 14:41:07 UTC) — the doubled observed band first seen at 10:41 UTC (FUT-050) has now held for four consecutive scored hours (10:41, 11:41, 12:41, 14:41 UTC; no 13:41 scored row). The 24h/72h windows match FUT-055's shape (24h all n=119 unchanged, live 12 vs 13, synthetic 107 vs 106; 72h all n=537 unchanged, live 58 vs 59, synthetic 479 vs 478 — windows slid, rows aged out, one new synthetic row in).

Method note: "synthetic" here is all non-live-target rows, as in FUT-046/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055 (24h all 119 − live 12 = synthetic 107; 72h all 537 − live 58 = synthetic 479). Windows are computed on `resolved_at` at the 15:23 UTC probe.

## 3. Last scheduler cycles (forecast production)

Forecasts written per UTC hour (live store, `ForecastModel.as_of`, last 9h at 15:23 UTC: 07:xx n=11, 08:xx n=11, 09:xx n=11, 10:xx n=11, 11:xx n=11, 12:xx n=11, 13:xx n=17, 14:xx n=11, 15:xx n=11):

- 13:xx UTC: 17 forecasts. 14:xx UTC: 11 forecasts. 15:xx UTC: 11 forecasts at probe (partial hour; includes the 15:10 refresh).
- Journal: `forecast_refresh_job` executed successfully 15:16:39 UTC; `forecast_scoring_job` completed 15:11:00 UTC (scored 0; 14:41:13 UTC scored 1).
- Verdict: last 3 cycles PASS for production (real forecasts each hour).

## 4. Fit-cost cap check

- Cap: `FUTURIS_FIT_MEMORY_BUDGET_MB=256` (resolved live this run via `resolve_fit_memory_budget(None)` → 256.0; `futuris/models/fit_cost.py`, TASK-FUT-017). Selection shortlists candidates against it and stamps `fit_cost_cap` when candidates drop (`futuris/models/selection.py`).
- Binding evidence: **zero** `fit_cost_cap` journal events since 2026-11-27 03:00 UTC — the cap has not bound in the checked window (same as FUT-045/FUT-046/FUT-047/FUT-050/FUT-053/FUT-054/FUT-055).
- OOM state: **no** OOM kill since 2026-11-28 06:00 UTC (journal grep for `oom|out of memory|killed process` returns zero matches). Today's kills remain the three already in FUT-045/FUT-047: 02:35, 04:09, 05:10 UTC. Service active/running, MainPID 63602 (unchanged since the 05:10 UTC restart; ActiveEnterTimestamp 2026-11-28 05:10:39 UTC), MemoryCurrent 307,175,424 bytes (~307M) vs MemoryMax 536,870,912 (512M). `/health` degraded (storage ok 13/13; forecasting unknown / no model probe — as in FUT-047/FUT-050/FUT-053/FUT-054/FUT-055). "Cap checked" still ≠ "cap proven to bind first"; the FUT-045 follow-up stands: instrument or reproduce a cap-binding fit before claiming the cap controls fit memory.
- Observed fault (not a scoring blocker, persists from FUT-054): `calibration_sweep_job` raised an exception again at 14:41:24 and 15:11:14 UTC (`futuris/infra/scheduler.py` line 751; ORA-02291 parent key not found on `evaluation_runs` insert, first filed in FUT-054). The scoring job completed cleanly at 14:41:13 and 15:11:00 UTC; flagged here for the coordinator as a calibration-lane defect, out of FUT-056 scope.

## 5. States

implemented N/A (evidence task) / tested YES (census + sweep + batch aggregates + cycle + journal checks run first-hand) / merged NO / deployed N/A / production-verified YES for the scoring-state, window-accuracy, cycle and cap claims above (live store read through the service's own storage layer; no service change, no restart by this task).

— Muse 7, 2026-11-28
