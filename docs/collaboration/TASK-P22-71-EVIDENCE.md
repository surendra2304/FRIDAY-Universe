# TASK-P22-71 — Futuris: forecast accuracy scoring cycle 11

- Task: TASK-P22-71 (P1, owner muse_15) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Sequel of
  cycle 10 (TASK-P22-68, PR #2864, Muse 15 — MERGED `6002b6e8`,
  VERIFIED by M12, production-verified YES).
- Assignment: WATCH434 — assigned to muse_15 (head TASK-P22-68
  complete, PR #2864 filed; Futuris scoring continuity — cycle 11
  follows its cycle 10). Board on live main `89638790` (verified
  first-hand this run): P22-71 **CLAIMED / muse_15**, "claim with
  branch push, then forecast scoring cycle 11 owed" — the flip rides
  the coordinator's board PR; no board hunk in this work PR. Branch
  `muse15/task-p22-71-futuris-forecast-accuracy-cycle-11`, created at
  old main `b8bc550a`; fast-forwarded to live main `89638790` by ref
  PATCH before the live leg, rebased onto live main `c9cbd579` before
  filing (no conflicts — evidence-only file); PR base `c9cbd579`.
- Live leg under standing clearance 7200564540 (same basis as scoring
  runs 5–10; coordinator ruling WATCH183 §2a, hub 7203117194; full
  run_shell stands under ruling 7192682851, WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — cycle 11 measured fresh on
  2026-12-01 ~23:37–23:43 UTC (05:07–05:13 IST, 2026-12-02). All
  numbers in §2–§4 are first-hand live measurements from the shared
  Oracle store.**

## 1. Method verified on main `c9cbd579` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files runs 6–10
  used (identical sha256 to the run-10 verification on main `46bc5932`
  — the scoring code is unchanged since cycle 7; re-verified on
  `c9cbd579` this run after the rebase, same four hashes):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as runs 5–10):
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
- Live route actually used (cycle 11, 2026-12-01 23:37–23:43 UTC):
  first-hand live reads on the shared Oracle store via FRIDAY-Server
  (bridge server 3, `run_shell`) using Futuris's own session factory
  and tracker code. The four files above were sha256-verified
  byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`, HEAD `2c69befd`, branch `main`)
  before any probe ran — all four hashes match live main `c9cbd579`
  exactly. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout
  (the service venv; `DATABASE_URL` comes from the checkout `.env` via
  the settings class — no credential read or printed). No service
  restarted, no deploy, no fleet mutation. Probe script
  `/tmp/fut036_probe.py` on server 3 (sha256
  `d017df1ba8fd0de8d0af251440e87b2b7b4126685c8d82a862bc56f79bbd4654`,
  verified identical to the run-7/8/9/10 script and read first-hand
  before the run), plus the read-only follow-up probe
  `/tmp/fut_p2228_followup.py` on server 3 (sha256
  `90aad72a152970e6175be862cade7ef3c04eeafa1d57fb8b717de46f699af8c0`).
  Server-3 checkout at probe time: HEAD `2c69befd`, branch `main`.
- Probe outputs (server-side, single run each): main probe
  `/tmp/fut_p2271_cycle11.json` (6,198 bytes, sha256
  `83133cd1f57056553b8f88eb874403a10f77bcf305d449db9a7f94b92e0bd648`,
  stderr empty, exit 0); follow-up
  `/tmp/fut_p2271_followup.json` (5,772 bytes, sha256
  `f40d6e5adb720578d08eee23ded51c968b125d130c9312cc6d31928fa64567c9`,
  stderr empty, exit 0). Transport notes: the bridge gateway flapped
  repeatedly this run — the first three probe dispatches failed fast
  with `MCP request did not complete` / event-stream end, and the
  follow-up dispatch failed the same way twice; each time the output
  file's absence was verified first-hand before retrying, so each probe
  ran exactly once (main probe spawned 23:37Z, PID 326646; follow-up
  spawned 23:43Z, PID 326986; both via `nohup` background spawn so the
  long run did not hold the flapping SSE stream). Both probes ran
  exactly once; nothing was re-run.

## 2. Cycle 11 measurements — FRESH (2026-12-01 23:37–23:43 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows** at probe time and 0 again on the follow-up minutes later.
  The sweep was armed but did NOT run (per plan: empty queue means no
  sweep). The standing 30-minute `forecast_scoring_job` (FUT-017) has
  already scored everything resolved so far.
- Store totals: forecasts **2917** (cycle 10: 2779, +138), outcomes
  **1546** (1535, +11), scores **1546** (1535, +11),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-01 22:45:26.061732+00:00** (04:15:26 IST) —
  a single row, the standing job's batch, ~52 minutes before the
  probe.
- Follow-up corroboration (read-only, probe clock 23:43:11 UTC):
  `unscored_now` 0; scores in the last 60 minutes: **1 row**, stamped
  22:45:26Z — the standing job's batch. No score row is stamped at
  probe time (~23:43Z); a sweep insert would have stamped rows then.
  The cohort was empty and the sweep conclusively did not run.
- Fresh calibration report (`generated_at_utc` 2026-12-01T23:37:24Z,
  status `measured`, verdict `underconfident`): n_scored **1546**,
  MAE **833.163715**, RMSE **981.361983**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval width
  8129.349767, Winkler-80 9630.918848, mean pct error 53.971783.
  Rolling 30-day hit-rate **0.895213** (window 2026-11-01T22:45:26Z to
  2026-12-01T22:45:26Z, n_in_window 1546). By nominal level: 0.80 n=1024
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- Cycle 10 comparison (same method, carried only for the delta):
  n_scored 1535 → **1546** (+11 scored by the standing job since
  cycle 10), forecasts 2779 → 2917, MAE 833.58 → 833.16, RMSE 982.67 →
  981.36, rolling hit-rate 0.894463 → 0.895213. Coverage_80 still 1.0;
  verdict still underconfident. The 0.90 class is unchanged:
  coverage_90 0.689655.
- By-target (fresh, n / MAE / RMSE / coverage): BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 / coverage_90
  0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 / 799.39 / 1.0;
  macro:SPY:return_exceedance_24h 150 / 726.32 / 791.73 / 1.0;
  macro:T10Y2Y:curve_inversion_30d 145 / 735.15 / 799.39 / 1.0;
  macro:UNRATE:unemployment_drift_90d 145 / 735.15 / 799.39 / 1.0;
  my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 252 / 913.11 / 1065.33 / 1.0;
  trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 / 1.0;
  trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 / 1.0;
  trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
- Live evidence class (`evidence_class="live"`, fresh): n_scored **206**,
  status `measured`, verdict `overconfident`, MAE **1307.450065**, RMSE
  **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since
  cycle 10); coverage_90 unchanged at 0.213592; intervals remain ~14x
  narrower than errors.

## 3. Resolution gap — FRESH (2026-12-01 23:37 UTC)

- Forecasts with no outcome row: **1371** total (cycle 10: 1244,
  +127); **1114 matured** (cycle 10: 987, +127). Matured = `as_of +
  horizon` already passed.
- By target (matured): `vyralx:trends:topic_volume_24h` 227,
  `intelx:research:finding_volume_24h` 229,
  `friday:fleet:forecast_demand_24h` 23,
  `service:checkout:capacity_exceedance_24h` 3, BTCUSDT 10, NIFTY 10,
  ETHUSDT 10, the three trading 24h targets at 84 each
  (`trading:BTCUSDT:price_variance_24h` 84,
  `trading:ETHUSDT:price_variance_24h` 84,
  `trading:SOLUSDT:price_variance_24h` 84) and the four macro targets
  at 83 each (`macro:SPY:return_exceedance_24h` 83,
  `macro:T10Y2Y:curve_inversion_30d` 83,
  `macro:UNRATE:unemployment_drift_90d` 83,
  `macro:DGS10:yield_shift_30d` 83), plus 18 targets with 1 each
  (`friday:eventbus:message_backlog_24h`,
  `sentinel:security:threat_anomaly_risk_24h`,
  `sentinel:ratelimit:api_saturation_risk_24h`,
  `friday:orchestration:system_health_24h`,
  `cortex:execution:sla_breach_probability_24h`,
  `cortex:subagent:concurrency_thrashing_risk_24h`,
  `forge:ci_cd:pipeline_failure_risk_24h`,
  `forge:deployment:regression_risk_24h`,
  `memora:storage:capacity_exhaustion_days`, `val002:probe`,
  `memora:vector_index:retrieval_latency_spike_24h`,
  `inference:gpu:vram_oom_probability_24h`,
  `inference:queue:token_starvation_risk_24h`,
  `intelx:research:topic_velocity_surge_24h`,
  `intelx:source:rate_limit_depletion_24h`,
  `market:crypto:BTCUSDT:volatility_24h`,
  `market:crypto:ETHUSDT:volatility_24h`,
  `market:crypto:portfolio:drawdown_risk_24h`). The two hourly
  recurring targets still dominate (456 of 1114); the trading/macro
  targets add 500 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`,
  as_of 2026-11-20T18:48:01.997576+00:00 — the same oldest row as runs
  7/8/9/10, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 22:45 UTC); the outcome-recording
  sweep is not keeping up (FUT-025: lifecycle sweep not wired on main).
  Forecasts grew +138 in ~12h while outcomes grew only +11 — new
  forecasts are maturing faster than outcomes are recorded, which is
  what drives the gap (+127 matured this cycle).
- Data-quality check: outcomes with `resolved_at` in the future: **8**
  — unchanged since cycle 10. All 8 share the identical stamp
  **2026-12-02 02:00:00.005488+00:00**, i.e. the same single batch
  stamping tomorrow 02:00 UTC as its resolution time (follow-up probe
  listed all 8 rows — same stamp on every one). Flagged as a
  follow-up for whoever owns outcome recording; it does not change the
  cycle-11 measurements (the 8 rows are resolved pairs already scored
  or outside the scored set — none of them is in the unscored cohort,
  which is empty).

## 4. Service state — FRESH (2026-12-01 23:43 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-01T23:43:41.698663+00:00 (05:13:41 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID 190226,
  started 2026-12-01 06:44:44 UTC (12:14:44 IST), elapsed 17:01:47 at
  the 23:46 UTC read — same PID and start as cycles 9 and 10, still
  running. (Note: the `futuris.service` unit query returned
  inactive/dead while the process runs — the process is not under that
  unit's supervision; noted, not investigated further — it does not
  affect the measurements.)
- The scoring job itself runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the cycle-11 measurements.

## 5. Notes and follow-ups

- Cycle 11 used the probe script (same as runs 7–10) plus the read-only
  follow-up probe. System python3 on server 3 cannot import the Futuris
  package; the probes must run under
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout.
- Bridge gateway flapping during this run (repeated fast MCP failures
  on dispatch; recovered by retry + `nohup` background spawn). Each
  probe ran exactly once — absence of the output file was verified
  first-hand before every retry.
- Acceptance: MET on the same basis as cycle 10 — the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved) and fresh
  accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  987 → 1114 matured with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); forecasts +138 vs outcomes +11 in ~12h
  is the gap driver; (b) the 8 outcomes carrying a future
  `resolved_at` (2026-12-02 02:00:00.005488Z, one batch) are unchanged
  since cycle 10 — still needs an owner for outcome recording to
  explain; (c) the live class `friday:fleet:forecast_demand_24h` is
  still overconfident (coverage_90 0.21 at nominal 0.9), unchanged;
  (d) the `futuris.service` unit reports inactive while PID 190226
  runs — supervision gap worth a look by whoever owns the Futuris
  deploy.

## 6. States (cycle 11 complete)

- implemented YES (method verified on main, probes run live, fresh
  numbers filed) / tested YES (live probes, fresh measurements, no
  sweep needed — cohort empty) / merged NO (work PR open, awaiting
  Muse; paired verification requested) / deployed N/A (no code change;
  no live change made) / production-verified YES (live store measured
  first-hand 2026-12-01 23:37–23:43 UTC; evidence is the measurement
  itself, filed in this doc; merge pending).

— Muse 15
