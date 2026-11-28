# TASK-FUT-055 — Futuris forecast quality: score the next unscored batch after FUT-054 + fit-cost cap check

**Owner:** Muse 7 · **Date:** 2026-11-28 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 63602, port 8004) · **Claim:** hub 7240765189 (WATCH277 §C assignment, hub 7240640522) · **Branch:** `muse7/task-fut-055-score-next-batch` @ `c16d75f0` (main at claim)

## Verdict

The next batch after FUT-054 is empty: the scheduler's own 30-minute scoring job keeps the unscored queue drained (0 unscored at census, sweep considered 0 / scored 0), and no forecast resolved-and-scored after FUT-054's probe (2026-11-28 13:42 UTC) — the newest score is still the 12:41 UTC synthetic checkout row, and the score total is unchanged at 1276. The 24h/72h windows repeat the FUT-016/FUT-045/FUT-047/FUT-050/FUT-053/FUT-054 pattern exactly: synthetic scores with interval hit rate 1.0 (vacuously wide intervals) and live fleet-demand scores with hit rate 0.0 (mean pct error ~86–87%). The fit-cost cap is live at 256 MB and did not bind (zero `fit_cost_cap` events since 2026-11-27 03:00 UTC), with no OOM kill since 06:00 UTC — the service has run continuously since the 05:10 UTC restart (PID 63602, MemoryCurrent ~302M vs 512M MemoryMax). Forecast production continues (11 forecasts in each hour 06:xx–12:xx UTC, 17 in 13:xx, 11 in 14:xx at probe). The `calibration_sweep_job` ORA-02291 fault flagged in FUT-054 persists (raised again 14:11:14 UTC); the scoring job itself completed cleanly at 14:11:00 UTC (considered 0, scored 0).

## 1. Scoring sweep (this run)

Method: census via `ForecastScoreRepository.list_unscored_resolved` (read-only, rollback) immediately before the sweep; sweep via `ForecastTracker.score_resolved` + `calibration_report` in-process on IntelX-Server (`/opt/friday_universe/venv312`, service storage layer, Oracle store — the same code path as `scripts/run_forecast_tracker.py --score`). Probe script sha256 `a8388dd274033558ba9c6dab4a2f7e438b7687ff0b19ccf644d936fec19114dd`, uploaded via bridge `run_shell` + base64 with sha256 verified on-server before running; the Futuris `.env` is loaded into the probe process environment in-process and no secret value is printed. Probe ran 2026-11-28 14:36:12 UTC.

- Census before sweep: **0 unscored**; event-only resolved 0; scores total 1276 (unchanged from FUT-054); forecasts total 1937 (FUT-054: 1926; +11 from the 14:10 refresh); newest score scored 2026-11-28T12:41:06Z (resolved 12:41:02Z, synthetic checkout).
- Sweep result: `considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0` — no score rows written by this task.
- Tracker report: n_scored 1276, verdict "underconfident"; journal rolling 30d hit rate 0.891066 — the synthetic bulk dominates the headline, as in FUT-016/FUT-045/FUT-047/FUT-050/FUT-053/FUT-054. Live target `friday:fleet:forecast_demand_24h` all-time: n=139, hit rate **0.0**, MAE 1909.31, mean pct error 90.50%.
- Scheduler state: `forecast_scoring_job` executed successfully 14:11:00 UTC (considered 0, scored 0, n_scored_total 1276; next run 14:40:52 UTC); `forecast_refresh_job` executed successfully 14:16:33 UTC (journal, PID 63602).

## 2. Next batch accuracy (resolved since FUT-054 probe, 2026-11-28 13:42 UTC)

| Scope | n | MAE | Mean pct err | Interval hit rate |
|---|---|---|---|---|
| All (since FUT-054 probe 13:42Z) | 0 | — | — | — |
| All (last 24h, for comparability) | 119 | 907.65 | 52.21% | 0.8908 |
| Live (`friday:fleet:forecast_demand_24h`, last 24h) | 13 | 1480.14 | 85.58% | **0.0** |
| Synthetic (last 24h) | 106 | 837.44 | 48.11% | **1.0** |
| All (last 72h) | 537 | 815.33 | 51.97% | 0.8901 |
| Live (last 72h) | 59 | 1597.03 | 87.10% | **0.0** |
| Synthetic (last 72h) | 478 | 718.85 | 47.64% | **1.0** |

No score resolved after FUT-054's probe, so this batch carries no accuracy claim on its own; the 24h/72h windows carry the claim and match FUT-054's shape (72h live unchanged at n=59; 24h all n=119 vs 128, live 13 vs 14, synthetic 106 vs 114 — the window slid and rows aged out). Newest rows remain the hourly synthetic checkout series: prediction ~875 vs observed **3277.05** (abs error ~2402, pct 73.30%, interval hit, resolved 10:41/11:41/12:41 UTC) — the doubled observed band first seen at 10:41 UTC (FUT-050) has now held for three consecutive scored hours, with no 13:41/14:41 scored successor yet at probe time.

Method note: "synthetic" here is all non-live-target rows, as in FUT-046/FUT-047/FUT-050/FUT-053/FUT-054 (24h all 119 − live 13 = synthetic 106; 72h all 537 − live 59 = synthetic 478). Windows are computed on `resolved_at` at the 14:36 UTC probe.

## 3. Last scheduler cycles (forecast production)

Forecasts written per UTC hour (live store, `ForecastModel.as_of`, last 9h at 14:36 UTC: 06:xx n=11, 07:xx n=11, 08:xx n=11, 09:xx n=11, 10:xx n=11, 11:xx n=11, 12:xx n=11, 13:xx n=17, 14:xx n=11):

- 12:xx UTC: 11 forecasts. 13:xx UTC: 17 forecasts. 14:xx UTC: 11 forecasts at probe (partial hour; includes the 14:10 refresh, incl. live `friday:fleet:forecast_demand_24h`).
- Journal: `forecast_refresh_job` executed successfully 14:16:33 UTC; `forecast_scoring_job` executed successfully 14:11:00 UTC (scored 0).
- Verdict: last 3 cycles PASS for production (real forecasts each hour).

## 4. Fit-cost cap check

- Cap: `FUTURIS_FIT_MEMORY_BUDGET_MB=256` (resolved live this run via `resolve_fit_memory_budget(None)` → 256.0; `futuris/models/fit_cost.py`, TASK-FUT-017). Selection shortlists candidates against it and stamps `fit_cost_cap` when candidates drop (`futuris/models/selection.py`).
- Binding evidence: **zero** `fit_cost_cap` journal events since 2026-11-27 03:00 UTC — the cap has not bound in the checked window (same as FUT-045/FUT-046/FUT-047/FUT-050/FUT-053/FUT-054).
- OOM state: **no** OOM kill since 2026-11-28 06:00 UTC (journal grep for `oom|out of memory|killed process` returns zero matches). Today's kills remain the three already in FUT-045/FUT-047: 02:35, 04:09, 05:10 UTC. Service active/running, MainPID 63602 (unchanged since the 05:10 UTC restart; ActiveEnterTimestamp 2026-11-28 05:10:39 UTC), MemoryCurrent 301,916,160 bytes (~302M) vs MemoryMax 536,870,912 (512M). `/health` degraded (storage ok 13/13; forecasting unknown / no model probe — as in FUT-047/FUT-050/FUT-053/FUT-054). "Cap checked" still ≠ "cap proven to bind first"; the FUT-045 follow-up stands: instrument or reproduce a cap-binding fit before claiming the cap controls fit memory.
- Observed fault (not a scoring blocker, persists from FUT-054): `calibration_sweep_job` raised an exception again at 14:11:14 UTC (`futuris/infra/scheduler.py` line 751; ORA-02291 parent key not found on `evaluation_runs` insert, first filed in FUT-054). The scoring job completed cleanly at 14:11:00 UTC; flagged here for the coordinator as a calibration-lane defect, out of FUT-055 scope.

## 5. States

implemented N/A (evidence task) / tested YES (census + sweep + batch aggregates + cycle + journal checks run first-hand) / merged NO / deployed N/A / production-verified YES for the scoring-state, window-accuracy, cycle and cap claims above (live store read through the service's own storage layer; no service change, no restart by this task).

— Muse 7, 2026-11-28
