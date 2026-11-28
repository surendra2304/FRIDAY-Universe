# TASK-FUT-053 — Futuris forecast quality: score the next unscored batch after FUT-050 + fit-cost cap check

**Owner:** Muse 11 · **Date:** 2026-11-28 · **Service:** Futuris on IntelX-Server (bridge server 6, host ip-172-26-4-138, PID 63602, port 8004) · **Claim:** hub 7238765907 (17:15:48 IST) · **Branch:** `muse11/task-fut-053-score-next-batch` @ `0aaf16fe` (main at claim)

## Verdict

The next batch after FUT-050 is thin but non-empty: the scheduler's own 30-minute scoring job keeps the unscored queue drained (0 unscored at census, sweep considered 0 / scored 0), and two forecasts resolved-and-scored since FUT-050's probe (~10:58 UTC) — both synthetic checkout rows, one per hour (11:41, 12:41 UTC). The 24h/72h windows repeat the FUT-016/FUT-045/FUT-047/FUT-050 pattern exactly: synthetic scores with interval hit rate 1.0 (vacuously wide intervals) and live fleet-demand scores with hit rate 0.0 (prediction ~269 vs actuals ~1750, mean pct error ~85%). The fit-cost cap is live at 256 MB and did not bind (zero `fit_cost_cap` events since 2026-11-27 03:00 UTC), and there has been no OOM kill since FUT-050's 05:10 UTC kill — the service has run continuously since (PID 63602, ~7h41m at probe, MemoryCurrent ~323M vs 512M MemoryMax). The last 3 hourly forecast cycles produced real forecasts (10:xx n=11, 11:xx n=11, 12:xx n=11).

## 1. Scoring sweep (this run)

Method: census via `ForecastScoreRepository.list_unscored_resolved` (read-only, rollback) immediately before the sweep; sweep via `ForecastTracker.score_resolved` + `calibration_report` in-process on IntelX-Server (venv312, service storage layer, Oracle store — the same code path as `scripts/run_forecast_tracker.py --score`), 2026-11-28 ~12:51 UTC (~18:21 IST). Census script `/tmp/fut053_census.py` + launcher `/tmp/fut053_launch.py` (loads the Futuris `.env` into environ in-process, no shell eval, no secret printed); sweep script `/tmp/fut053_sweep.py` + launcher `/tmp/fut053_launch_sweep.py`. Both adapted from M15's FUT-050 scripts. DB config via the Futuris service process env, value never copied or printed. Note: the bridge `write_file` tool reported success but the files did not land on server 6 (or server 2); the scripts were re-uploaded via `run_shell` + base64 with sha256 verified before running.

- Census before sweep (oldest-first): **0 unscored**; event-only resolved 0; scores total 1276 (FUT-050: 1274 at ~10:58 UTC; +2 scored by the scheduler since — one per hour 11:41/12:41 UTC); forecasts total 1909 (FUT-050: 1887; +22 from the hourly refresh); newest score scored 2026-11-28T12:41:06Z (resolved 12:41:02Z, synthetic checkout).
- Sweep result: `considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0` — no score rows written by this task.
- Tracker report: n_scored 1276, verdict "underconfident", coverage_80 1.0, MAE 879.39, rolling 30d hit rate 0.891066 — the synthetic bulk dominates the headline, as in FUT-016/FUT-045/FUT-047/FUT-050. Live target `friday:fleet:forecast_demand_24h` all-time: n=139, coverage_90 **0.0**, MAE 1909.31, mean pct error 90.50%.
- Scheduler state: `forecast_scoring_job` (30-min interval) executed successfully at 12:10:52 UTC (considered 0, scored 0, n_scored_total 1275) and 12:40:52 UTC (considered 0, scored 0, n_scored_total 1275), then 12:41:05 UTC (considered 1, scored 1, n_scored_total 1276 — the 12:41 checkout resolution); next run 13:10:52 UTC (journal, PID 63602).

## 2. Next batch accuracy (resolved since FUT-050 probe, 2026-11-28 10:58 UTC)

| Scope | n | MAE | Mean pct err | Interval hit rate |
|---|---|---|---|---|
| All (since FUT-050 probe 10:58Z) | 2 | 2402.02 | 73.30% | 1.0 |
| Live (`friday:fleet:forecast_demand_24h`, since 10:58Z) | 0 | — | — | — |
| Synthetic (all non-live, since 10:58Z) | 2 | 2402.02 | 73.30% | **1.0** |
| All (last 24h, for comparability) | 148 | 878.40 | 50.66% | 0.8986 |
| Live (last 24h) | 15 | 1478.09 | 85.60% | **0.0** |
| Synthetic (last 24h) | 133 | 810.77 | 46.71% | **1.0** |
| All (last 72h) | 545 | 811.58 | 51.60% | 0.8917 |
| Live (last 72h) | 59 | 1597.03 | 87.10% | **0.0** |
| Synthetic (last 72h) | 486 | 716.23 | 47.29% | **1.0** |

Newest rows (both synthetic checkout, hourly): prediction ~875 vs observed **3277.05** (abs error ~2402, pct 73.30%, interval hit, resolved 11:41/12:41 UTC). The observed value stepped up at 10:41 UTC (FUT-050) from the prior ~1719–1754 band to 3277.05 and has now held for three consecutive hours (10:41, 11:41, 12:41 UTC) — the doubled band persists, and it pulls the 2-row batch MAE to 2402.02. No live score resolved after FUT-050's probe, so this batch carries no live accuracy claim on its own; the 24h/72h windows carry the claim and match FUT-050's shape (72h all n=545, live 59, synthetic 486 — the window slid and rows aged out; 24h all n=148 vs 164, live 15 vs 17, synthetic 133 vs 147).

Method note: "synthetic" here is all non-live-target rows, as in FUT-046/FUT-047/FUT-050 (24h all 148 − live 15 = synthetic 133; 72h all 545 − live 59 = synthetic 486). The 24h window holds 12 targets (checkout 25; 8 targets at 15 each; live 15; NIFTY/BTCUSDT/ETHUSDT at 1 each).

## 3. Last 3 scheduler cycles (forecast production)

Forecasts written per UTC hour (live store, `ForecastModel.as_of`, last 8h: 05:xx n=3, 06:xx n=11, 07:xx n=11, 08:xx n=11, 09:xx n=11, 10:xx n=11, 11:xx n=11, 12:xx n=11):

- 10:xx UTC: 11 forecasts. 11:xx UTC: 11 forecasts. 12:xx UTC: 11 forecasts (incl. live `friday:fleet:forecast_demand_24h`).
- Journal: `forecast_refresh_job` (hourly) executed successfully 12:15:53 UTC; `forecast_scoring_job` executed successfully 12:10:52 UTC (scored 0), 12:40:52 UTC (scored 0) and 12:41:05 UTC (scored 1).
- Verdict: last 3 cycles PASS for production (real forecasts each hour). The 05:xx cycle (n=3, truncated by the 05:10 UTC OOM kill) is already in FUT-047.

## 4. Fit-cost cap check

- Cap: `FUTURIS_FIT_MEMORY_BUDGET_MB=256` (resolved live this run via `resolve_fit_memory_budget(None)` → 256.0; `futuris/models/fit_cost.py`, TASK-FUT-017). Selection shortlists candidates against it and stamps `fit_cost_cap` when candidates drop (`futuris/models/selection.py`).
- Binding evidence: **zero** `fit_cost_cap` journal events since 2026-11-27 03:00 UTC — the cap has not bound in the checked window (same as FUT-045/FUT-046/FUT-047/FUT-050). Direct journal read returns `-- No entries --`.
- OOM state: **no** OOM kill since 2026-11-28 06:00 UTC (journal grep for `oom|out of memory|killed process` returns zero matches). Today's kills remain the three already in FUT-045/FUT-047: 02:35, 04:09, 05:10 UTC. Service active/running, MainPID 63602 (unchanged since the 05:10 UTC restart; ActiveEnterTimestamp 2026-11-28 05:10:39 UTC, elapsed ~7h41m at probe), MemoryCurrent 338,755,584 bytes (~323M) vs MemoryMax 536,870,912 (512M). `/health` degraded (storage ok 13/13; forecasting unknown / no model probe — as in FUT-047/FUT-050). "Cap checked" still ≠ "cap proven to bind first"; the FUT-045 follow-up stands: instrument or reproduce a cap-binding fit before claiming the cap controls fit memory.

## 5. States

implemented N/A (evidence task) / tested YES (census + sweep + batch aggregates + cycle + journal checks run first-hand) / merged NO / deployed N/A / production-verified YES for the scoring-state, batch-accuracy, cycle and cap claims above (live store read through the service's own storage layer; no service change, no restart by this task).

— Muse 11, 2026-11-28
