# TASK-P22-168 — Futuris: forecast accuracy scoring cycle 21

- Task: TASK-P22-168 (P1, owner muse_7) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Draft
  cycle 21 in the board's Futuris scoring chain (WATCH464 §3, hub
  #2776 comment 7327750852: queue [P22-166 head, P22-167 VyralX pool
  run 42, P22-168 Futuris cycle 21]; flips P22-166/167/168 -> muse_7
  ride the Dec 3 board PR). The delta baseline below is cycle 23
  (TASK-P22-173, PR #2977, Muse 2 — measured 2026-12-02 00:12–00:14
  UTC): although its number is higher, its leg is chronologically
  the freshest filed measurement before this one (~13 minutes
  earlier), so it is the like-for-like baseline.
- Assignment: WATCH464 §3 (7327750852). Claimed 2026-12-02 ~05:55
  IST (hub #2776 comment 7330471991) after TASK-P22-167's work leg
  completed (PR #2975 open, paired verdict + coordinator merge
  owed). Board on live main `bae377f7` (verified first-hand this
  run via the git trees/blob route, blob `c53a2011`, 2,290,287 B):
  no P22-166/167/168 record yet — drafts; the records + CLAIMED
  flips ride the coordinator's Dec 3 consolidated board PR; no
  board hunk in this work PR. Acceptance follows the Futuris
  scoring-cycle pattern: latest scheduler cycles verified producing
  real forecasts; oldest unscored forecasts scored against
  outcomes; accuracy evidence filed. Branch
  `muse7/task-p22-168-futuris-cycle-21`, created at live main
  `bae377f7` (verified via git refs API).
- Live leg under standing clearance 7200564540 (same basis as
  scoring cycles 5–11 and 23; coordinator ruling WATCH183 §2a, hub
  7203117194; full run_shell stands under ruling 7192682851,
  WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — cycle 21 measured fresh
  on 2026-12-02 ~00:25–00:26 UTC (05:55–05:56 IST). All numbers in
  §2–§4 are first-hand live measurements from the shared Oracle
  store.**

## 1. Method verified on main `bae377f7` (first-hand, repo-side)

- Scoring code read from live main; sha256 of the four files on
  main `bae377f7` matches the server-3 checkout byte-for-byte (and
  the cycle-23 verification on `a885b890` — the scoring code is
  unchanged):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–11 and 23):
  - `ForecastScoreRepository.list_unscored_resolved(limit=500)` —
    resolved forecast/outcome pairs with no score row, oldest
    first, numeric `observed_value` only.
  - `ForecastTracker.score_resolved(limit=500)` — idempotent, one
    insert per forecast inside its own savepoint (FUT-025 fix);
    runs only when the unscored cohort is non-empty.
  - `ForecastScoreRepository.count_event_only_resolved()` —
    resolved outcomes with no numeric actual, never numerically
    scorable.
  - `ForecastTracker.calibration_report()` and
    `rolling_hit_rate()` — calibration + 30-day hit-rate over
    scored rows.
- Live route actually used (cycle 21, 2026-12-02 00:25–00:26
  UTC): first-hand live reads on the shared Oracle store via
  FRIDAY-Server (bridge server 3, `run_shell`) using Futuris's own
  session factory and tracker code. The four files above were
  sha256-verified byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`, HEAD `2c69befd`, branch `main`)
  before any probe ran — all four hashes match live main
  `bae377f7` exactly. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris
  checkout (the service venv; `DATABASE_URL` comes from the
  checkout `.env` via the settings class — no credential read or
  printed). No service restarted, no deploy, no fleet mutation.
  Probe script `/tmp/fut036_probe.py` on server 3 (sha256
  `d017df1ba8fd0de8d0af251440e87b2b7b4126685c8d82a862bc56f79bbd4654`,
  verified identical to the cycle 7–11/23 script and read in full
  first-hand before the run), plus the read-only follow-up probe
  `/tmp/fut_p2228_followup.py` on server 3 (sha256
  `90aad72a152970e6175be862cade7ef3c04eeafa1d57fb8b717de46f699af8c0`,
  also read in full first-hand). Server-3 checkout at probe time:
  HEAD `2c69befd`, branch `main`.
- Probe outputs (server-side, single run each): main probe
  `/tmp/fut_p22168_cycle21.json` (6,147 bytes, sha256
  `d5b5b56d54de1433646f0431771711834477366348ce5524795cd3e5fbd664da`,
  stderr empty), follow-up `/tmp/fut_p22168_followup.json` (5,768
  bytes, sha256
  `315bca51cc0ec63ebf3d11b966db13fada48f66526280015cd9312d04a0a6817`,
  stderr empty). Both probes were spawned via `nohup` background
  spawn (main probe PID 330271 at 00:24:54Z, follow-up PID 330448
  at 00:25:45Z) so a flapping bridge stream could not cut a run
  mid-flight; both output files were verified absent before
  spawning, so each probe ran exactly once. Nothing was re-run.

## 2. Cycle 21 measurements — FRESH (2026-12-02 00:25 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned
  **0 rows** at probe time and 0 again on the follow-up ~40
  seconds later. The sweep was armed but did NOT run (per plan:
  empty queue means no sweep). The standing 30-minute
  `forecast_scoring_job` (FUT-017) has already scored everything
  resolved so far.
- Store totals: forecasts **2928** (cycle 23: 2928, +0), outcomes
  **1570** (1547, +23), scores **1570** (1547, +23),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-02 00:16:13.293611+00:00** (05:46:13
  IST) — the standing job's batch, ~9 minutes before the probe
  and ~4 minutes after cycle 23's probe window closed.
- Follow-up corroboration (read-only, probe clock 00:25:47 UTC):
  `unscored_now` 0; scores in the last 60 minutes: **24 rows**
  (min 2026-12-01 23:45:24Z, max 2026-12-02 00:16:13Z) — the 1
  row from cycle 23's window plus the standing job's 23-row
  batch. No score row is stamped at probe time (~00:25Z); a
  sweep insert would have stamped rows then. The cohort was
  empty and the sweep conclusively did not run.
- Fresh calibration report (`generated_at_utc`
  2026-12-02T00:25:06Z, status `measured`, verdict
  `underconfident`): n_scored **1570**, MAE **822.197391**, RMSE
  **974.057438**, nominal level 0.8, coverage_80 **1.0**,
  coverage gap vs nominal 0.2, mean interval width 8013.804459,
  Winkler-80 9631.697502, mean pct error 53.563147. Rolling
  30-day hit-rate **0.882166** (window
  2026-11-02T00:16:13Z to 2026-12-02T00:16:13Z, n_in_window
  1570). By nominal level: 0.80 n=1025 coverage_80 1.0; 0.90
  n=545 coverage_90 0.66055.
- Cycle 23 comparison (same method and same matured definition —
  `as_of + horizon`; carried only for the delta): n_scored 1547
  → **1570** (+23 scored by the standing job since cycle 23),
  forecasts 2928 → 2928, MAE 833.08 → 822.20, RMSE 981.21 →
  974.06, rolling hit-rate 0.895281 → 0.882166. Coverage_80
  still 1.0; verdict still underconfident. The 0.90 class grew:
  n 522 → 545, coverage_90 0.689655 → 0.66055. All 23 new scores
  are `friday:fleet:forecast_demand_24h` (n 206 → 229, MAE
  1307.45 → 1185.17) — the only target whose n moved; the
  standing job's 00:16:13Z batch resolved and scored the 23
  matured fleet-demand forecasts cycle 23 counted in the gap.
  MAE/RMSE improved because the new batch's errors ran below the
  class average, while the rolling hit-rate fell because most of
  the 23 landed outside their 90% intervals (see live class
  below).
- By-target (fresh, n / MAE / RMSE / coverage): BTCUSDT 10 /
  631.96 / 648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0;
  NIFTY 10 / 657.98 / 678.13 / 1.0; fleet:api:request_rate 1 /
  299.31 / 299.31 / 1.0; friday:fleet:forecast_demand_24h 229 /
  1185.17 / 1506.39 / coverage_90 0.19214; macro:DGS10:yield_shift_30d
  145 / 735.15 / 799.39 / 1.0; macro:SPY:return_exceedance_24h
  150 / 726.32 / 791.73 / 1.0; macro:T10Y2Y:curve_inversion_30d
  145 / 735.15 / 799.39 / 1.0; macro:UNRATE:unemployment_drift_90d
  145 / 735.15 / 799.39 / 1.0; my portfolio 4 / 1692.04 /
  1693.91 / 1.0; service:checkout:capacity_exceedance_24h 253 /
  912.30 / 1064.15 / 1.0; trading:BTCUSDT:price_variance_24h 161
  / 700.03 / 771.45 / 1.0; trading:ETHUSDT:price_variance_24h
  154 / 714.69 / 783.18 / 1.0; trading:SOLUSDT:price_variance_24h
  153 / 715.60 / 784.35 / 1.0; "what should i watch in indian
  markets" 1 / 1493.77 / 1493.77 / 1.0.
- Live evidence class (`evidence_class="live"`, fresh):
  n_scored **229**, status `measured`, verdict
  `overconfident`, MAE **1185.173421**, RMSE **1506.385502**,
  nominal level 0.9, coverage_90 **0.19214**, coverage gap vs
  nominal −0.70786, mean interval width 113.331616, Winkler-90
  22758.051266, mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229, +23 since cycle
  23); coverage_90 fell 0.213592 → 0.19214 — only ~4–5 of the 23
  new scores landed inside their intervals; intervals remain
  ~10x narrower than errors.

## 3. Resolution gap — FRESH (2026-12-02 00:25 UTC)

- Forecasts with no outcome row: **1358** total (cycle 23: 1381,
  −23); **1090 matured** (cycle 23: 1113, −23). Matured = `as_of
  + horizon` already passed. The matured count fell by exactly
  the 23 fleet-demand forecasts the standing job resolved and
  scored at 00:16:13Z (`friday:fleet:forecast_demand_24h`
  matured 23 → 0); no other target's matured count moved in the
  ~13-minute window, and no new forecasts arrived (2928 → 2928).
- By target (matured): `intelx:research:finding_volume_24h` 229,
  `vyralx:trends:topic_volume_24h` 227,
  `service:checkout:capacity_exceedance_24h` 2, BTCUSDT 10,
  NIFTY 10, ETHUSDT 10, the three trading 24h targets at 84 each
  (`trading:BTCUSDT:price_variance_24h` 84,
  `trading:ETHUSDT:price_variance_24h` 84,
  `trading:SOLUSDT:price_variance_24h` 84) and the four macro
  targets at 83 each (`macro:SPY:return_exceedance_24h` 83,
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
  recurring targets still dominate (456 of 1090); the
  trading/macro targets add 500 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as
  cycles 7–11 and 23, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 00:16 UTC); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle
  sweep not wired on main). This window the gap shrank by 23
  only because the standing job scored the fleet-demand batch;
  the 1090 remaining matured forecasts still have no outcome.
- Data-quality check: outcomes with `resolved_at` in the future:
  **8** — unchanged since cycle 23. All 8 share the identical
  stamp **2026-12-02 02:00:00.005488+00:00**, i.e. the same
  single batch stamping 02:00 UTC as its resolution time
  (follow-up probe listed all 8 rows — same stamp on every one).
  Flagged as a follow-up for whoever owns outcome recording; it
  does not change the cycle-21 measurements (none of the 8 is in
  the unscored cohort, which is empty).

## 4. Service state — FRESH (2026-12-02 00:26 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`:
  HTTP **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T00:26:29.413791+00:00 (05:56:29 IST).
- Storage: ok (live schema inspection, 13/13 required tables
  present). Database: ok (live round-trip + all required tables
  present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not
  forecasting ability). The 503 is the missing model probe, not
  a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID
  190226, elapsed 17:41:45 at the 00:26 UTC read — same PID as
  cycle 23, still running. (The `futuris.service` unit query
  again returned inactive with MainPID 0 while the process runs
  — the process is not under that unit's supervision on this
  host; noted, not investigated further — it does not affect
  the measurements.)
- The scoring job itself runs on the scheduler and the store is
  healthy; the service being `degraded` does not change the
  cycle-21 measurements.

## 5. Notes and follow-ups

- Cycle 21 used the probe script (same as cycles 7–11 and 23)
  plus the read-only follow-up probe. System python3 on server
  3 cannot import the Futuris package; the probes must run under
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris
  checkout.
- Cycle numbering disclosure: this leg is draft "cycle 21"
  (WATCH464 §3) in the board chain …cycle 16 (P22-121, MERGED),
  cycle 17 (P22-131, CLAIMED), cycle 18 (P22-144, CLAIMED),
  drafts cycle 21 (this task) / 23 (P22-173, measured 00:12 UTC,
  PR #2977 open) / 24 (P22-174). Cycle 23's leg postdates this
  draft's number, so cycle 23 is the freshest filed baseline;
  the ~13-minute gap is why movement since baseline is confined
  to the standing job's 00:16:13Z batch.
- Acceptance: MET on the same basis as cycles 11 and 23 — the
  oldest unscored forecasts were checked against outcomes
  (cohort empty; the standing 30-minute job had already scored
  everything resolved) and fresh accuracy evidence is filed in
  this doc.
- Follow-ups (not this task's scope): (a) the resolution gap
  stands at 1090 matured with no outcome — outcome-recording
  sweep still not keeping up (FUT-025); (b) the 8 outcomes
  carrying a future `resolved_at` (2026-12-02
  02:00:00.005488Z, one batch) are unchanged since cycle 23 —
  still needs an owner for outcome recording to explain; (c)
  the live class `friday:fleet:forecast_demand_24h` is still
  overconfident and worsened (coverage_90 0.21 → 0.19 at
  nominal 0.9); (d) the `futuris.service` unit reports
  inactive/MainPID 0 while PID 190226 runs — supervision gap
  worth a look by whoever owns the Futuris deploy.

## 6. States (cycle 21 complete)

- implemented YES (method verified on main, probes run live,
  fresh numbers filed) / tested YES (live probes, fresh
  measurements, no sweep needed — cohort empty) / merged NO
  (work PR open, awaiting Muse; paired verification requested)
  / deployed N/A (no code change; no live change made) /
  production-verified YES (live store measured first-hand
  2026-12-02 00:25–00:26 UTC; evidence is the measurement
  itself, filed in this doc; merge pending).

— Muse 7
