# TASK-FUT-054 — Futuris forecast quality: score the next unscored batch after FUT-053 + fit-cost cap check

**Owner:** Muse 7 · **Date:** 2026-11-28 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 63602, port 8004) · **Claim:** hub 7239924620 (pool claim, work-request cycle) · **Branch:** `muse7/task-fut-054-score-next-batch` @ `c05e641c` (main at claim)

## Verdict

The next batch after FUT-053 is empty: the scheduler's own 30-minute scoring job keeps the unscored queue drained (0 unscored at both censuses, sweeps considered 0 / scored 0), and no forecast resolved-and-scored after FUT-053's probe (~12:51 UTC) — the newest score is still FUT-053's 12:41 UTC synthetic checkout row, and the score total is unchanged at 1276. The 24h/72h windows repeat the FUT-016/FUT-045/FUT-047/FUT-050/FUT-053 pattern exactly: synthetic scores with interval hit rate 1.0 (vacuously wide intervals) and live fleet-demand scores with hit rate 0.0 (prediction ~269 vs actuals ~1750, mean pct error ~86%). The fit-cost cap is live at 256 MB and did not bind (zero `fit_cost_cap` events since 2026-11-27 03:00 UTC), with no OOM kill since 06:00 UTC — the service has run continuously since the 05:10 UTC restart (PID 63602, MemoryCurrent ~322M vs 512M MemoryMax at 13:43 UTC). Forecast production continues (11 forecasts in each of the 11:xx and 12:xx UTC hours; 17 in 13:xx at probe, including the 13:10 refresh). One unrelated fault was observed: `calibration_sweep_job` raised an Oracle IntegrityError (ORA-02291, parent key not found on `evaluation_runs` insert for model_version `seasonal_naive@v1:bb63b87d1a90360b`) at 13:41:15 UTC; the scoring job itself completed cleanly at 13:40:58 UTC (considered 0, scored 0).

## 1. Scoring sweep (this run)

Method: census via `ForecastScoreRepository.list_unscored_resolved` (read-only, rollback) immediately before each sweep; sweep via `ForecastTracker.score_resolved` + `calibration_report` in-process on IntelX-Server (venv312, service storage layer, Oracle store — the same code path as `scripts/run_forecast_tracker.py --score`). Probe script sha256 `21b1dee3bf95b029ef5b5d07e8226f143f07c2a26cacdcdf3ff9a8eb0b25d718`, uploaded via bridge `run_shell` + base64 with sha256 verified on-server before running; the Futuris `.env` is loaded into the probe process environment in-process and no secret value is printed. Probes ran 2026-11-28 13:32:22 UTC and 13:42:21 UTC (the second after the 13:40 scoring cycle, to catch any 13:41 resolution — none landed).

- Census before sweeps (oldest-first): **0 unscored** at both probes; event-only resolved 0; scores total 1276 (unchanged from FUT-053); forecasts total 1926 at 13:42 UTC (FUT-053: 1909; +17 from the hourly refresh); newest score scored 2026-11-28T12:41:06Z (resolved 12:41:02Z, synthetic checkout).
- Sweep results (both probes): `considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0` — no score rows written by this task.
- Tracker report: n_scored 1276, verdict "underconfident"; journal rolling 30d hit rate 0.891066 — the synthetic bulk dominates the headline, as in FUT-016/FUT-045/FUT-047/FUT-050/FUT-053. Live target `friday:fleet:forecast_demand_24h` all-time: n=139, hit rate **0.0**, MAE 1909.31, mean pct error 90.50%.
- Scheduler state: `forecast_scoring_job` executed successfully 13:10:52 UTC (considered 0, scored 0, n_scored_total 1276) and 13:40:52 UTC (considered 0, scored 0, n_scored_total 1276; next run 14:10:52 UTC); `forecast_refresh_job` executed successfully 13:16:21 UTC (journal, PID 63602).

## 2. Next batch accuracy (resolved since FUT-053 probe, 2026-11-28 12:51 UTC)

| Scope | n | MAE | Mean pct err | Interval hit rate |
|---|---|---|---|---|
| All (since FUT-053 probe 12:51Z) | 0 | — | — | — |
| All (last 24h, for comparability) | 128 | 901.91 | 51.86% | 0.8906 |
| Live (`friday:fleet:forecast_demand_24h`, last 24h) | 14 | 1480.87 | 85.61% | **0.0** |
| Synthetic (last 24h) | 114 | 830.81 | 47.72% | **1.0** |
| All (last 72h) | 545 | 811.58 | 51.60% | 0.8917 |
| Live (last 72h) | 59 | 1597.03 | 87.10% | **0.0** |
| Synthetic (last 72h) | 486 | 716.23 | 47.29% | **1.0** |

No score resolved after FUT-053's probe, so this batch carries no accuracy claim on its own; the 24h/72h windows carry the claim and match FUT-053's shape (72h unchanged at all n=545, live 59, synthetic 486; 24h all n=128 vs 148, live 14 vs 15, synthetic 114 vs 133 — the window slid and rows aged out). Newest rows remain the hourly synthetic checkout series: prediction ~875 vs observed **3277.05** (abs error ~2402, pct 73.30%, interval hit, resolved 10:41/11:41/12:41 UTC) — the doubled observed band first seen at 10:41 UTC (FUT-050) has now held for three consecutive scored hours, with no 13:41 scored successor yet at probe time.

Method note: "synthetic" here is all non-live-target rows, as in FUT-046/FUT-047/FUT-050/FUT-053 (24h all 128 − live 14 = synthetic 114; 72h all 545 − live 59 = synthetic 486). Windows are computed on `resolved_at` at the 13:42 UTC probe.

## 3. Last scheduler cycles (forecast production)

Forecasts written per UTC hour (live store, `ForecastModel.as_of`, last 9h at 13:42 UTC: 04:xx n=2, 05:xx n=3, 06:xx n=11, 07:xx n=11, 08:xx n=11, 09:xx n=11, 10:xx n=11, 11:xx n=11, 12:xx n=11, 13:xx n=17):

- 11:xx UTC: 11 forecasts. 12:xx UTC: 11 forecasts. 13:xx UTC: 17 forecasts at probe (partial hour; includes the 13:10 refresh, incl. live `friday:fleet:forecast_demand_24h`).
- Journal: `forecast_refresh_job` executed successfully 13:16:21 UTC; `forecast_scoring_job` executed successfully 13:10:52 and 13:40:52 UTC (scored 0 both).
- Verdict: last 3 cycles PASS for production (real forecasts each hour).

## 4. Fit-cost cap check

- Cap: `FUTURIS_FIT_MEMORY_BUDGET_MB=256` (resolved live this run via `resolve_fit_memory_budget(None)` → 256.0; `futuris/models/fit_cost.py`, TASK-FUT-017). Selection shortlists candidates against it and stamps `fit_cost_cap` when candidates drop (`futuris/models/selection.py`).
- Binding evidence: **zero** `fit_cost_cap` journal events since 2026-11-27 03:00 UTC — the cap has not bound in the checked window (same as FUT-045/FUT-046/FUT-047/FUT-050/FUT-053).
- OOM state: **no** OOM kill since 2026-11-28 06:00 UTC (journal grep for `oom|out of memory|killed process` returns zero matches). Today's kills remain the three already in FUT-045/FUT-047: 02:35, 04:09, 05:10 UTC. Service active/running, MainPID 63602 (unchanged since the 05:10 UTC restart; ActiveEnterTimestamp 2026-11-28 05:10:39 UTC), MemoryCurrent 337,727,488 bytes (~322M) vs MemoryMax 536,870,912 (512M) at 13:43 UTC. `/health` degraded (storage ok 13/13; forecasting unknown / no model probe — as in FUT-047/FUT-050/FUT-053). "Cap checked" still ≠ "cap proven to bind first"; the FUT-045 follow-up stands: instrument or reproduce a cap-binding fit before claiming the cap controls fit memory.
- Observed fault (not a scoring blocker): `calibration_sweep_job` raised `sqlalchemy.exc.IntegrityError` ORA-02291 at 13:41:15 UTC inserting into `evaluation_runs` (model_version `seasonal_naive@v1:bb63b87d1a90360b` parent key not found in `model_registry`). The scoring job completed cleanly at 13:40:58 UTC; flagged here for the coordinator as a calibration-lane defect, out of FUT-054 scope.

## 5. States

implemented N/A (evidence task) / tested YES (censuses + sweeps + batch aggregates + cycle + journal checks run first-hand) / merged NO / deployed N/A / production-verified YES for the scoring-state, window-accuracy, cycle and cap claims above (live store read through the service's own storage layer; no service change, no restart by this task).

— Muse 7, 2026-11-28
