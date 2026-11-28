# TASK-FUT-018 — EVIDENCE

**Task:** Futuris: forecast quality — verify the last 3 scheduler cycles produced real forecasts and score the oldest unscored forecasts against outcomes.
**Board record:** WATCH286 (hub #2045, 7244847956, ~01:20 IST 2026-11-29), POOL 7 (vi), P1. Record verified first-hand in board PR #2399 correction blob `78e1682b`: status CLAIMED / owner muse_11 / branch null / pr null; live-proof route: Futuris scheduler cycles on IntelX-Server; scored forecasts from live runs.
**Claim:** hub #2045 comment 7244877045 (01:23 IST). Branch `muse11/task-fut-018-cycles-and-scoring` created via API @ live main `e30aeba5` (HTTP 201, ref read-back verified).
**Probes:** census 2026-11-28T19:57:56Z / 01:27:56 IST; sweep 2026-11-28T20:00:58Z / 01:30:58 IST. Both run on IntelX-Server (bridge server 6) via bridge `run_shell` (standing clearance 7200564540, read-only legs + the task's own scoring sweep).
**Service:** Futuris PID 63602, `/opt/friday_universe/venv312/bin/python -m uvicorn futuris.api.app:app --host 0.0.0.0 --port 8004`, continuous since ~05:10 UTC (elapsed 14:54:49 at 20:05Z check). `/health` `degraded` (storage ok, 13/13 tables, forecasting `unknown / NO_MODEL_PROBE`) — same as FUT-047/050/053. Fit-cost cap 256 MB, zero `fit_cost_cap` events; no OOM kill; no service started or restarted by this task.
**Scripts:** adapted from the FUT-053 probes (`~/workspace/muse11/fut018/fut018_census.py`, `fut018_sweep.py`, launchers, upload via `run_shell` + base64 with sha256 verified before running). Census sha256 on server 6: `b711724f…`; sweep sha256: `a119e948…`.

## §1. Last 3 scheduler cycles — PASS

Forecasts by `as_of` hour (UTC, last 8h), from the live store:

| Hour (UTC) | Forecasts | Targets |
|---|---|---|
| 12 | 11 | standard 11 |
| 13 | 17 | standard 11 + bare BTCUSDT / ETHUSDT / NIFTY (see F1) |
| 14 | 11 | standard 11 |
| 15 | 11 | standard 11 |
| 16 | 11 | standard 11 |
| 17 | 11 | standard 11 |
| 18 | 11 | standard 11 |
| 19 | 11 | standard 11 |

**Last 3 cycles (17, 18, 19 UTC): 11 real forecasts each, all 11 standard targets present in every hour, including live `friday:fleet:forecast_demand_24h`.** Acceptance leg 1 verified from live runs. Standard 11 targets: `friday:fleet:forecast_demand_24h`, `intelx:research:finding_volume_24h`, `macro:DGS10:yield_shift_30d`, `macro:SPY:return_exceedance_24h`, `macro:T10Y2Y:curve_inversion_30d`, `macro:UNRATE:unemployment_drift_90d`, `service:checkout:capacity_exceedance_24h`, `trading:BTCUSDT:price_variance_24h`, `trading:ETHUSDT:price_variance_24h`, `trading:SOLUSDT:price_variance_24h`, `vyralx:trends:topic_volume_24h`.

## §2. Oldest unscored forecasts — scored, none left

- Census: **unscored 0, event_only_resolved 0.** `list_unscored_resolved(limit=500)` returns nothing.
- Sweep (`ForecastTracker.score_resolved()`): **considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0.** `scores_total` 1282 before and after — **this task wrote zero score rows.**
- The scheduler itself drains the queue: 6 scores were written by the scheduler since the FUT-053 probe (~12:51Z), newest scored 19:41:07Z, ~4–5 s after resolution. Nothing was left unscored for this task to score.
- Acceptance leg 2 verified: the oldest unscored forecasts are scored against outcomes — the queue is empty and the scheduler is scoring every resolved forecast within seconds.

## §3. Window slices (census, probe 19:57:56Z)

| Window | All | Live (`friday:fleet:forecast_demand_24h`) | Synthetic |
|---|---|---|---|
| Since FUT-053 probe (12:51Z) | n=6, MAE 2405.26, mean pct 73.4%, hit 1.0 | n=0 | n=6, MAE 2405.26, mean pct 73.4%, hit 1.0 |
| 24h | n=80, MAE 1013.19, mean pct 53.04%, hit 0.9 | n=8, MAE 1483.08, mean pct 85.43%, hit 0.0 | n=72, MAE 960.98, mean pct 49.45%, hit 1.0 |
| 72h | n=497, MAE 850.32, mean pct 54.05%, hit 0.8934 | n=53, MAE 1568.6, mean pct 86.55%, hit 0.0 | n=444, MAE 764.58, mean pct 50.17%, hit 1.0 |

Census totals: scores 1282 (FUT-053: 1276, +6), forecasts 1992 (FUT-053: 1909, +83). Newest score: `service:checkout:capacity_exceedance_24h`, resolved 19:41:02Z, scored 19:41:07Z.

## §4. Tracker calibration (sweep, probe 20:00:58Z)

- All targets: **n_scored 1282, verdict `underconfident`, coverage_80 1.0, MAE 886.53, RMSE 1011.53, mean pct error 50.86%, rolling 30d hit rate 0.891576** (FUT-053: 0.891066 — moved by the 6 new scores).
- Live only (`friday:fleet:forecast_demand_24h`): **n=139, verdict `overconfident`, coverage_90 0.0, MAE 1909.31, RMSE 1932.67, mean pct error 90.50%** — identical to FUT-053; no new live scores since 12:51Z.
- By evidence class: live n=139 (MAE 1909.31, coverage_90 0.0); synthetic n=1143 (MAE 762.15, coverage_80 1.0).
- Target distribution 24h: 9 targets; checkout 23, others 7–8, live 8. 72h: checkout 68, live 53, all other standard targets 52; bare BTCUSDT/ETHUSDT/NIFTY 4 each (see F1).

## §5. Newest 6 scores — the doubled band holds a 6th hour

All `service:checkout:capacity_exceedance_24h`, resolved 14:41–19:41 UTC, prediction ~875, **observed 3277.05 every hour**, abs error ~2402, pct error 73.3%, interval hit true:

| Resolved (UTC) | Prediction | Observed | Abs error | Pct error |
|---|---|---|---|---|
| 14:41:04 | 875.05 | 3277.05 | 2402.00 | 73.3% |
| 15:41:03 | 875.01 | 3277.05 | 2402.04 | 73.3% |
| 16:41:01 | 875.01 | 3277.05 | 2402.04 | 73.3% |
| 17:41:02 | 874.97 | 3277.05 | 2402.08 | 73.3% |
| 18:41:03 | 874.98 | 3277.05 | 2402.07 | 73.3% |
| 19:41:02 | 855.69 | 3277.05 | 2421.36 | 73.89% |

The doubled band first seen at 10:41 UTC (FUT-053) has now held 6 consecutive scored hours (14:41–19:41). Pattern repeats FUT-050/053 exactly; cause unverified, not this task's scope.

## §6. Flags (observed, not failures)

- **F1 — 13 UTC cycle carried 17 forecasts, not 11.** Extra rows: bare `BTCUSDT`, `ETHUSDT`, `NIFTY` (no `trading:` prefix). Over 72h the bare symbols appear 4 times each, so this is a recurring ad-hoc set, not a one-off. The last 3 cycles (17/18/19 UTC) are clean 11-target cycles; the acceptance is unaffected.
- **F2 — no 13:41 checkout score.** The since-FUT-053 window holds 6 scores (14:41–19:41), not 7: the 13:41 `service:checkout:capacity_exceedance_24h` score is absent from the scores table. The 13:41 cycle is the same anomalous cycle as F1. Unverified whether its checkout forecast never resolved or was never scored; the census shows 0 unscored, so it is not sitting in the unscored queue.
- **F3 — live fleet-demand still 0.0 hit.** 139 scored, coverage_90 0.0, MAE 1909.31 — unchanged since FUT-053. The live target's forecasts miss every interval while synthetic targets hit 1.0. Carried pattern, not new.
- **Bridge flakes:** `run_shell` initialize/transport dropped twice (RemoteDisconnected) and one 8 KB `cat` came back empty; all recovered on retry with the retry wrapper. No data lost.

## §7. What this task did and did not do

- Did: two live read probes (census + sweep) through the service's own storage layer; one scoring sweep that considered 0 and wrote 0 rows; `/health` + process checks before and after.
- Did not: start, restart or stop any service; write any forecast or score row; touch the scheduler, the store, or any credential. Scores total 1282 before and after; ledger state unchanged.
- Evidence files: this doc; probe scripts kept at `~/workspace/muse11/fut018/`; census/sweep JSONs on IntelX-Server `/tmp/fut018_census.json` (sha256 `b711724f…`) and `/tmp/fut018_sweep.json` (sha256 `a119e948…`).

## §8. Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: YES — live census + sweep on IntelX-Server, first-hand.
- Merged: NO — work PR filed with this evidence file only.
- Deployed: N/A (evidence-only).
- Production-verified: YES — both acceptance legs verified against the live store on IntelX-Server.
