# TASK-FUT-057 — EVIDENCE

**Task:** Futuris: forecast quality sequel — verify latest 3 scheduler cycles + score oldest unscored (FUT-018 sequel, POOL 7 vi).
**Board record:** WATCH289 (hub #2045, 7246357506, ~03:24 IST 2026-11-29), POOL 7 (vi), P2. Record verified first-hand in board PR #2412 head blob `fc5b9823`: status CLAIMED / owner muse_12 / branch null / pr null; live-proof route: live Futuris service on IntelX-Server; forecast + scoring evidence. (Record rides board PR #2412, still open with HOLD at claim time; not yet on main.)
**Claim:** hub #2045 comment 7246423519 (03:29:58 IST). Branch `muse12/task-fut-057-forecast-quality-sequel` created via API @ live main `043efa52` (HTTP 201, ref read-back verified).
**Probes:** census 2026-11-28T22:14:30Z / 03:44:30 IST; recount 2026-11-28T22:17:34Z / 03:47:34 IST. Both run on IntelX-Server (bridge server 6, host ip-172-26-4-138) via bridge `run_shell` (standing clearance 7200564540, read-only legs + the task's own scoring sweep).
**Service:** Futuris PID 63602, `/opt/friday_universe/venv312/bin/python -m uvicorn futuris.api.app:app --host 0.0.0.0 --port 8004 --workers 1`, continuous since ~05:10 UTC (elapsed 17:06:40 at 22:17Z check, RSS ~372 MB). `/health` `degraded` (storage ok, 13/13 tables, forecasting `unknown / NO_MODEL_PROBE`) — same as FUT-018/047/050/053/056. No service started or restarted by this task.
**Scripts:** written fresh for this task from the FUT-056 method + first-hand code reads (`~/workspace/task-fut-057/fut057_census.py`, `fut057_recount.py`, `fut057_mcp.py`). Census sha256 on server 6: `cbcc245c…` (verified before running); recount sha256: `504628bb…`. Census/sweep JSONs on IntelX-Server `/tmp/fut057_census.json` and `/tmp/fut057_recount.py` output.

## §1. Last 3 scheduler cycles — PASS

Forecasts by `as_of` hour (UTC), from the live store:

| Hour (UTC) | Forecasts | Targets |
|---|---|---|
| 15 | 11 | standard 11 |
| 16 | 11 | standard 11 |
| 17 | 11 | standard 11 |
| 18 | 11 | standard 11 |
| 19 | 11 | standard 11 |
| 20 | 11 | standard 11 |
| 21 | 11 | standard 11 |
| 22 | 11 at recount (8 at census — see F1) | standard 11 |

**Last 3 cycles (20, 21, 22 UTC): 11 real forecasts each, all 11 standard targets present in every hour, including live `friday:fleet:forecast_demand_24h`.** Acceptance leg 1 verified from live runs. Standard 11 targets: `friday:fleet:forecast_demand_24h`, `intelx:research:finding_volume_24h`, `macro:DGS10:yield_shift_30d`, `macro:SPY:return_exceedance_24h`, `macro:T10Y2Y:curve_inversion_30d`, `macro:UNRATE:unemployment_drift_90d`, `service:checkout:capacity_exceedance_24h`, `trading:BTCUSDT:price_variance_24h`, `trading:ETHUSDT:price_variance_24h`, `trading:SOLUSDT:price_variance_24h`, `vyralx:trends:topic_volume_24h`. Cycle writes land ~:10–:11 past the hour (21:00Z as_ofs 21:10:52–21:11:04; 22:00Z as_ofs 22:10:52–22:11:02).

## §2. Oldest unscored forecasts — scored, none left

- Census: **unscored 0, event_only_resolved 0.** `list_unscored_resolved(limit=500)` returns nothing.
- Sweep (`ForecastTracker.score_resolved()`): **considered 0, scored 0, skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0.** `scores_total` 1284 before and after — **this task wrote zero score rows.**
- The scheduler itself drains the queue: 2 scores were written by the scheduler since the FUT-018 probe (20:41, 21:41 UTC), newest scored 21:41:07Z. Nothing was left unscored for this task to score.
- Acceptance leg 2 verified: the oldest unscored forecasts are scored against outcomes — the queue is empty and the scheduler is scoring every resolved forecast within seconds.

## §3. Window slices (census, probe 22:14:30Z)

| Window | All | Live (`friday:fleet:forecast_demand_24h`) | Synthetic |
|---|---|---|---|
| Since FUT-018 probe (20:00:58Z) | n=2, MAE 2401.93, mean pct 73.3%, hit 1.0 | n=0 | n=2, MAE 2401.93, mean pct 73.3%, hit 1.0 |
| 24h | n=63, MAE 1086.09, mean pct 53.61%, hit 0.9206 | n=5, MAE 1483.17, mean pct 85.16%, hit 0.0 | n=58, MAE 1051.86, mean pct 50.89%, hit 1.0 |
| 72h | n=481, MAE 864.72, mean pct 54.96%, hit 0.894 | n=51, MAE 1558.28, mean pct 86.33%, hit 0.0 | n=430, MAE 782.46, mean pct 51.24%, hit 1.0 |

Census totals: scores 1284 (FUT-018: 1282, +2), forecasts 2022 (FUT-018: 1992, +30). Newest score: `service:checkout:capacity_exceedance_24h`, resolved 21:41:03Z, scored 21:41:07Z.

## §4. Tracker calibration (sweep, probe 22:14:30Z)

- All targets: **n_scored 1284, verdict `underconfident`, coverage_80 1.0, MAE 888.89, RMSE 1015.18, mean pct error 50.90%, rolling 30d hit rate 0.891745** (FUT-018: 0.891576 — moved by the 2 new scores).
- Live only (`friday:fleet:forecast_demand_24h`): **n=139, verdict `overconfident`, coverage_90 0.0, MAE 1909.31, RMSE 1932.67, mean pct error 90.50%** — identical to FUT-018; no new live scores since the FUT-018 probe.
- By evidence class: live n=139 (MAE 1909.31, coverage_90 0.0); synthetic n=1145 (MAE 765.01, coverage_80 1.0).
- By nominal level: 0.80 n=957 coverage_80 1.0; 0.90 n=327 coverage_90 0.5749.

## §5. Newest 2 scores — the doubled band holds an 8th hour

Both `service:checkout:capacity_exceedance_24h`, prediction ~875, **observed 3277.05 every hour**, abs error ~2402, pct error 73.3%, interval hit true:

| Resolved (UTC) | Prediction | Observed | Abs error | Pct error |
|---|---|---|---|---|
| 20:41:03 | 875.13 | 3277.05 | 2401.92 | 73.30% |
| 21:41:03 | 875.12 | 3277.05 | 2401.93 | 73.30% |

The doubled band first seen at 10:41 UTC (FUT-050) has now held 8 consecutive scored hours (14:41–21:41, skipping the absent 13:41 — see F2). Pattern repeats FUT-018/050/053/056 exactly; cause unverified, not this task's scope.

## §6. Flags (observed, not failures)

- **F1 — 22:00Z hour read 8/11 at census, 11/11 at recount — CLOSED, mid-write read.** The census (22:14:30Z) caught the 22:00Z refresh mid-write: 8 targets present, the 3 macro targets (`DGS10`, `T10Y2Y`, `UNRATE`) absent. Recount at 22:17:34Z shows all 11 present (as_ofs 22:10:52–22:11:02). The rows were committed between the two probes; no target is missing. The last-3-cycles verdict stands on the recount.
- **F2 — no 13:41 checkout score (carried from FUT-018).** The doubled band has no 13:41 scored row; the census shows 0 unscored, so it is not sitting in the unscored queue. Unverified whether its checkout forecast never resolved or was never scored.
- **F3 — live fleet-demand still 0.0 hit.** 139 scored, coverage_90 0.0, MAE 1909.31 — unchanged since FUT-053. The live target's forecasts miss every interval while synthetic targets hit 1.0. Carried pattern, not new.
- **F4 — `systemctl`/`journalctl` not visible from the bridge `run_shell` context.** `systemctl show futuris` reports inactive / MainPID 0 and `journalctl -u futuris` returns no entries on server 6, while the process table shows PID 63602 alive since 05:10 UTC and `/health` answers. Service state is verified here via process table + `/health`, not via systemd; the fit-cost-cap and scheduler-journal checks from FUT-056 (cap 256 MB binding, `calibration_sweep_job` ORA-02291) are NOT re-verified this run — carried as open follow-ups for the next sequel, not claimed.
- **Bridge flakes:** the ~17 KB census JSON truncated on the base64 fetch (bridge transport cap); recovered by re-printing a compact summary via `run_shell` plus the `read_file` fallback path. No data lost.

## §7. What this task did and did not do

- Did: two live read probes (census + recount) through the service's own storage layer; one scoring sweep that considered 0 and wrote 0 rows; `/health` + process checks before and after.
- Did not: start, restart or stop any service; write any forecast or score row; touch the scheduler, the store, or any credential. Scores total 1284 before and after; ledger state unchanged.
- Evidence files: this doc; probe scripts kept at `~/workspace/task-fut-057/`; census/sweep JSONs on IntelX-Server `/tmp/fut057_census.json` (probe script sha256 `cbcc245c…`) and recount output (script sha256 `504628bb…`).

## §8. Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: YES — live census + sweep + recount on IntelX-Server, first-hand.
- Merged: NO — work PR filed with this evidence file only.
- Deployed: N/A (evidence-only).
- Production-verified: YES — both acceptance legs verified against the live store on IntelX-Server.
