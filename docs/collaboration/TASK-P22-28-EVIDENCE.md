# TASK-P22-28 — Futuris: forecast accuracy scoring cycle 7

- Task: TASK-P22-28 (P1, owner muse_14) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Sequel of
  P21-06 cycle 6 (M17, still in progress, pr null at filing — cycle 7
  was measured independently with the same method and does not depend
  on cycle 6's filing).
- Claim: hub #2776 comment 7304125311, 2026-12-01 ~12:59 IST, on
  coordinator assignment in WATCH420 R3 (hub #2776 comment 7303785514)
  — re-slot TP11 → M14 (TP11 2h bar passed; branch @ 88ebdc6b, no
  commits, no hub post since claim). Branch
  `muse14/task-p22-28-futuris-forecast-accuracy-scoring-cycle-7`,
  created from main `d49bd8f3` (board blob `dac78037` == WATCH420's
  hash, verified first-hand); board flip rides in the coordinator's
  board PR — no board hunk in this work PR. Board note for WATCH421:
  the board's branch field reads
  `musetp11/task-p22-28-futuris-accuracy-scoring-cycle-7` (missing
  "forecast"); the real TP11 branch is
  `musetp11/task-p22-28-futuris-forecast-accuracy-scoring-cycle-7`.
- Live leg under standing clearance 7200564540 (same basis as scoring
  runs 5–8; coordinator ruling WATCH183 §2a, hub 7203117194).
- **Status of this doc: LIVE PROBES RUN — cycle 7 measured fresh on
  2026-12-01 ~13:00–13:03 IST (07:30–07:33 UTC). All numbers in §2–§4
  are first-hand live measurements from the shared Oracle store.**

## 1. Method verified on main `d49bd8f3` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files runs 6/8
  used (identical sha256 to the run-7 verification on main `50c870af`
  — the scoring code is unchanged):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as runs 5–8):
  - `ForecastScoreRepository.list_unscored_resolved(limit=500)` —
    resolved forecast/outcome pairs with no score row, oldest first,
    numeric `observed_value` only.
  - `ForecastTracker.score_resolved(limit=500)` — idempotent, one
    insert per forecast inside its own savepoint (FUT-025 fix); runs
    only when the unscored cohort is non-empty.
  - `ForecastScoreRepository.count_event_only_resolved()` — resolved
    outcomes with no numeric actual, never numerically scorable.
  - `ForecastTracker.calibration_report()` and `rolling_hit_rate()` —
    calibration + 30-day hit-rate over scored rows.
- Live route actually used (cycle 7, 2026-12-01 07:30–07:33 UTC):
  first-hand live reads on the shared Oracle store via FRIDAY-Server
  (bridge server 3, `run_shell`) using Futuris's own session factory
  and tracker code. The four files above were sha256-verified
  byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`) before any probe ran — all four
  hashes match main `d49bd8f3` exactly. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout
  (the service venv; `DATABASE_URL` comes from the checkout `.env` via
  the settings class — no credential read or printed). No service
  restarted, no deploy, no fleet mutation. Probe script
  `/tmp/fut036_probe.py` on server 3 (sha256
  `d017df1ba8fd0de8d0af251440e87b2b7b4126685c8d82a862bc56f79bbd4654`,
  verified identical to the run-7/8 script before the run), plus a
  read-only follow-up probe `/tmp/fut_p2228_followup.py` on server 3
  for the totals/report re-read and the sweep forensics below.
  Server-3 checkout at probe time: HEAD `2c69befd`, branch `main`,
  with uncommitted `FRIDAY/src/friday/voice/livekit_worker.py`
  modification and untracked scratch belonging to other agents — left
  untouched; probes read only.
- Disclosure: the first probe's stdout head was cut by this run's own
  `tail` filter, so the sweep block was not retained verbatim. The
  sweep conclusion in §2 does not rest on the lost lines: the
  follow-up probe (read-only, no sweep) shows zero score rows stamped
  at probe time — the only score row in the 60 minutes before the
  follow-up is stamped 2026-12-01 07:15:23Z, ~15 minutes before the
  first probe ran — and `list_unscored_resolved` re-checked minutes
  after the probe still returns 0. A sweep insert would have stamped
  rows at probe time (~07:31Z); none exist. The cohort was empty.

## 2. Cycle 7 measurements — FRESH (2026-12-01 07:30–07:33 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows** at probe time and 0 again on the follow-up minutes later.
  The sweep was armed but did NOT run (per plan: empty queue means no
  sweep). The standing 30-minute `forecast_scoring_job` (FUT-017) has
  already scored everything resolved so far.
- Store totals: forecasts **2735** (run 7: 1439), outcomes **1532**,
  scores **1532**, `count_event_only_resolved` **0**. Last scoring
  batch (max `scored_at`): **2026-12-01 07:15:23.962969+00:00**
  (12:45:23 IST) — a single row, the standing job's batch.
- Fresh calibration report (`generated_at_utc` 2026-12-01T07:33:00Z,
  status `measured`, verdict `underconfident`): n_scored **1532**,
  MAE **833.800759**, RMSE **983.055539**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval width
  8110.940379, Winkler-80 9623.808733, mean pct error 54.172603.
  Rolling 30-day hit-rate **0.894256** (window 2026-11-01T07:15:23Z to
  2026-12-01T07:15:23Z, n_in_window 1532). By nominal level: 0.80 n=1010
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- Run 7 comparison (same method, carried only for the delta): n_scored
  952 → **1532** (+580 scored by the standing job since run 7),
  forecasts 1439 → 2735, MAE 912.62 → 833.80, RMSE 1041.75 → 983.06,
  rolling hit-rate 0.883403 → 0.894256. Coverage_80 still 1.0; verdict
  still underconfident. The 0.90 class improved: coverage_90 0.52766 →
  0.689655.
- By-target (fresh, n / MAE / RMSE / coverage): BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 / coverage_90
  0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 / 799.39 / 1.0;
  macro:SPY:return_exceedance_24h 150 / 726.32 / 791.73 / 1.0;
  macro:T10Y2Y:curve_inversion_30d 145 / 735.15 / 799.39 / 1.0;
  macro:UNRATE:unemployment_drift_90d 145 / 735.15 / 799.39 / 1.0;
  my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 238 / 921.91 / 1080.02 / 1.0;
  trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 / 1.0;
  trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 / 1.0;
  trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
- Live evidence class (`evidence_class="live"`, fresh): n_scored **206**,
  status `measured`, verdict `overconfident`, MAE **1307.450065**, RMSE
  **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=111 in run 7 → 206 now);
  coverage_90 improved from 0.0 but intervals remain ~14x narrower
  than errors.

## 3. Resolution gap — FRESH (2026-12-01 07:31 UTC)

- Forecasts with no outcome row: **1203** total; **954 matured**
  (run 7: 487 total, 239 matured — the gap grew sharply while the
  forecast store nearly doubled). Matured = `as_of + horizon` already
  passed.
- By target (matured): `vyralx:trends:topic_volume_24h` 211,
  `intelx:research:finding_volume_24h` 213,
  `friday:fleet:forecast_demand_24h` 7,
  `trading:ETHUSDT:price_variance_24h` 69,
  `macro:SPY:return_exceedance_24h` 68,
  `macro:T10Y2Y:curve_inversion_30d` 68,
  `trading:SOLUSDT:price_variance_24h` 69, BTCUSDT 8, NIFTY 8,
  `trading:BTCUSDT:price_variance_24h` 69,
  `macro:UNRATE:unemployment_drift_90d` 68,
  `macro:DGS10:yield_shift_30d` 68, ETHUSDT 8, `val002:probe` 1, and
  17 targets with 1 each
  (friday:orchestration:system_health_24h,
  cortex:execution:sla_breach_probability_24h,
  cortex:subagent:concurrency_thrashing_risk_24h,
  forge:ci_cd:pipeline_failure_risk_24h,
  forge:deployment:regression_risk_24h,
  memora:storage:capacity_exhaustion_days,
  memora:vector_index:retrieval_latency_spike_24h,
  inference:gpu:vram_oom_probability_24h,
  friday:eventbus:message_backlog_24h,
  sentinel:security:threat_anomaly_risk_24h,
  sentinel:ratelimit:api_saturation_risk_24h,
  inference:queue:token_starvation_risk_24h,
  intelx:research:topic_velocity_surge_24h,
  intelx:source:rate_limit_depletion_24h,
  market:crypto:BTCUSDT:volatility_24h,
  market:crypto:ETHUSDT:volatility_24h,
  market:crypto:portfolio:drawdown_risk_24h) plus
  `service:checkout:capacity_exceedance_24h` with 2. The two hourly
  recurring targets still dominate (424 of 954), but the six
  trading/macro 24h–30d targets now add 410 matured between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`,
  as_of 2026-11-20T18:48:01.997576+00:00 — the same oldest row as runs
  7/8, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 07:15 UTC); the outcome-recording
  sweep is not keeping up (FUT-025: lifecycle sweep not wired on main).
- Data-quality check: outcomes with `resolved_at` in the future: **8**
  (run 7: 0 — NEW). All 8 share the identical stamp
  **2026-12-02 02:00:00.005488+00:00** (~18.5 h after probe time),
  i.e. a single batch stamping tomorrow 02:00 UTC as its resolution
  time. Flagged as a follow-up for whoever owns outcome recording; it
  does not change the cycle-7 measurements (the 8 rows are resolved
  pairs already scored or outside the scored set — none of them is in
  the unscored cohort, which is empty).

## 4. Service state — FRESH (2026-12-01 07:32 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-01T07:32:48Z (13:02:48 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID 190226,
  started 2026-12-01 06:44:44 UTC (12:14:44 IST), uptime 48:04 at
  probe time — restarted today, after run 8's PID 35287 (Nov 26).
- The scoring job itself runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the cycle-7 measurements.

## 5. Notes and follow-ups

- The `--report-only` flag of `scripts/run_forecast_tracker.py` returns
  `{}` by construction (its guard only prints the report when scoring
  ran or the flag is absent); the plain no-flag invocation prints the
  report. Cycle 7 used the probe script (same as runs 7/8) plus the
  read-only follow-up probe.
- System python3 on server 3 cannot import the Futuris package; the
  probes must run under `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  239 → 954 matured with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) 8 outcomes now carry a future
  `resolved_at` (2026-12-02 02:00:00.005488Z, one batch) — needs an
  owner for outcome recording to explain; (c) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9) though improved from 0.0.

## 6. States (cycle 7 complete)

- implemented COMPLETE (method verified on main, probes run live,
  fresh numbers filed) / tested COMPLETE (live probes, fresh
  measurements, no sweep needed — cohort empty) / merged NO (work PR
  open, awaiting Muse; paired verification requested) /
  deployed N/A (no code change; no live change made) /
  production-verified YES (live store measured first-hand 2026-12-01
  07:30–07:33 UTC; evidence is the measurement itself, filed in this
  doc; merge pending).

— Muse 14
