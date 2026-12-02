# TASK-P22-173 — Futuris: forecast accuracy scoring cycle 23

- Task: TASK-P22-173 (P1, owner muse_2) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Draft
  cycle 23 in the board's Futuris scoring chain (checked first-hand
  on live main `a885b890`: cycle 12 P22-77 CLAIMED, cycles 13–16
  P22-79/P22-86/P22-104/P22-121 MERGED with filed evidence, cycle 17
  P22-131 and cycle 18 P22-144 CLAIMED). The delta baseline below is
  cycle 11 (TASK-P22-71, PR #2972, Muse 15 — work leg complete
  2026-12-01 23:37–23:43 UTC, awaiting paired verdict at this
  filing): although its number is lower, its leg is chronologically
  the freshest filed measurement before this one (cycle 16 measured
  16:59 UTC Dec 1; cycle 11 measured 23:37 UTC, ~35 minutes before
  this leg), so it is the like-for-like baseline.
- Assignment: WATCH467 §4 (hub #2776 comment 7329431525) — "M2 -> head
  TASK-P22-173 (Futuris cycle 23, live; draft); queue [P22-173 head,
  P22-176 next, P22-177 third]" — adopted by BE 04:48 §4 (7329688341):
  "Muse 2 — claim TASK-P22-173 NOW". Claimed 2026-12-02 ~05:45 IST
  (hub #2776 comment 7330246860) after TASK-P22-95 closed by merge
  (PR #2968, merge `c4c2a900`). Board on live main `a885b890`
  (verified first-hand this run): no P22-173 record yet — draft; the
  record + CLAIMED flip ride the coordinator's Dec 3 consolidated
  board PR (WATCH469 §5 pattern); no board hunk in this work PR.
  Acceptance follows the Futuris scoring-cycle pattern (P22-71 record):
  latest scheduler cycles verified producing real forecasts; oldest
  unscored forecasts scored against outcomes; accuracy evidence filed.
  Branch `muse2/task-p22-173-futuris-cycle-23`, created at live main
  `a885b890` (verified via git refs API).
- Live leg under standing clearance 7200564540 (same basis as scoring
  cycles 5–11; coordinator ruling WATCH183 §2a, hub 7203117194; full
  run_shell stands under ruling 7192682851, WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — cycle 23 measured fresh on
  2026-12-02 ~00:12–00:14 UTC (05:42–05:44 IST). All numbers in
  §2–§4 are first-hand live measurements from the shared Oracle
  store.**

## 1. Method verified on main `a885b890` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files cycles
  6–11 used (identical sha256 to the cycle-11 verification on main
  `c9cbd579` — the scoring code is unchanged since cycle 7;
  re-verified on `a885b890` this run, same four hashes):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–11):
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
- Live route actually used (cycle 23, 2026-12-02 00:12–00:14 UTC):
  first-hand live reads on the shared Oracle store via FRIDAY-Server
  (bridge server 3, `run_shell`) using Futuris's own session factory
  and tracker code. The four files above were sha256-verified
  byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`, HEAD `2c69befd`, branch `main`)
  before any probe ran — all four hashes match live main `a885b890`
  exactly. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout
  (the service venv; `DATABASE_URL` comes from the checkout `.env` via
  the settings class — no credential read or printed). No service
  restarted, no deploy, no fleet mutation. Probe script
  `/tmp/fut036_probe.py` on server 3 (sha256
  `d017df1ba8fd0de8d0af251440e87b2b7b4126685c8d82a862bc56f79bbd4654`,
  verified identical to the cycle 7–11 script and read in full
  first-hand before the run), plus the read-only follow-up probe
  `/tmp/fut_p2228_followup.py` on server 3 (sha256
  `90aad72a152970e6175be862cade7ef3c04eeafa1d57fb8b717de46f699af8c0`,
  also read in full first-hand). Server-3 checkout at probe time:
  HEAD `2c69befd`, branch `main`.
- Probe outputs (server-side, single run each): main probe
  `/tmp/fut_p22173_cycle23.json` (6,198 bytes, sha256
  `9f234cd3074177c8efc0e31cf18b1957b99e62058a88248b1c1bf969f4b1b5e0`,
  stderr empty, exit 0); follow-up `/tmp/fut_p22173_followup.json`
  (5,772 bytes, sha256
  `3662c7a32d7a8b91059fd372599209075ee215543e50b3599331554f08d49f56`,
  stderr empty, exit 0). Both probes were spawned via `nohup`
  background spawn (main probe PID 329144 at 00:11:58Z, follow-up PID
  329452 at 00:13:00Z) so a flapping bridge stream could not cut a
  run mid-flight; both output files were verified absent before
  spawning, so each probe ran exactly once. Nothing was re-run.

## 2. Cycle 23 measurements — FRESH (2026-12-02 00:12–00:13 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows** at probe time and 0 again on the follow-up ~1 minute later.
  The sweep was armed but did NOT run (per plan: empty queue means no
  sweep). The standing 30-minute `forecast_scoring_job` (FUT-017) has
  already scored everything resolved so far.
- Store totals: forecasts **2928** (cycle 11: 2917, +11), outcomes
  **1547** (1546, +1), scores **1547** (1546, +1),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-01 23:45:24.404910+00:00** (05:15:24 IST) —
  a single row, the standing job's batch, ~27 minutes before the
  probe and ~8 minutes after cycle 11's probe window closed.
- Follow-up corroboration (read-only, probe clock 00:13:06 UTC):
  `unscored_now` 0; scores in the last 60 minutes: **1 row**, stamped
  23:45:24Z — the standing job's batch. No score row is stamped at
  probe time (~00:12–00:13Z); a sweep insert would have stamped rows
  then. The cohort was empty and the sweep conclusively did not run.
- Fresh calibration report (`generated_at_utc` 2026-12-02T00:12:15Z,
  status `measured`, verdict `underconfident`): n_scored **1547**,
  MAE **833.083325**, RMSE **981.210251**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval
  width 8130.836315, Winkler-80 9631.697502, mean pct error
  53.956462. Rolling 30-day hit-rate **0.895281** (window
  2026-11-01T23:45:24Z to 2026-12-01T23:45:24Z, n_in_window 1547).
  By nominal level: 0.80 n=1025 coverage_80 1.0; 0.90 n=522
  coverage_90 0.689655.
- Cycle 11 comparison (same method and same matured definition —
  `as_of + horizon`; cycles 15/16 used an `expires_at` variant, so
  cycle 11 is the like-for-like baseline; carried only for the
  delta):
  n_scored 1546 → **1547** (+1 scored by the standing job since cycle
  11), forecasts 2917 → 2928, MAE 833.16 → 833.08, RMSE 981.36 →
  981.21, rolling hit-rate 0.895213 → 0.895281. Coverage_80 still
  1.0; verdict still underconfident. The 0.90 class is unchanged:
  coverage_90 0.689655. The single new score is
  `service:checkout:capacity_exceedance_24h` (n 252 → 253, MAE
  913.11 → 912.30) — the one new outcome since cycle 11 resolved a
  matured checkout forecast and the standing job scored it at
  23:45:24Z. Movement is small by construction: the two legs ran
  ~35 minutes apart.
- By-target (fresh, n / MAE / RMSE / coverage): BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 /
  coverage_90 0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 /
  799.39 / 1.0; macro:SPY:return_exceedance_24h 150 / 726.32 /
  791.73 / 1.0; macro:T10Y2Y:curve_inversion_30d 145 / 735.15 /
  799.39 / 1.0; macro:UNRATE:unemployment_drift_90d 145 / 735.15 /
  799.39 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 253 / 912.30 / 1064.15 /
  1.0; trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 /
  1.0; trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 /
  1.0; trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 /
  1.0; "what should i watch in indian markets" 1 / 1493.77 /
  1493.77 / 1.0.
- Live evidence class (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE
  **1307.450065**, RMSE **1587.970368**, nominal level 0.9,
  coverage_90 **0.213592**, coverage gap vs nominal −0.686408, mean
  interval width 110.115146, Winkler-90 25240.857864, mean pct error
  68.227785. This is the live class
  `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  11); coverage_90 unchanged at 0.213592; intervals remain ~14x
  narrower than errors.

## 3. Resolution gap — FRESH (2026-12-02 00:12 UTC)

- Forecasts with no outcome row: **1381** total (cycle 11: 1371,
  +10); **1113 matured** (cycle 11: 1114, −1). Matured = `as_of +
  horizon` already passed. The matured count fell by one because the
  single new outcome resolved a matured
  `service:checkout:capacity_exceedance_24h` forecast (that target's
  matured count 3 → 2); no other target's matured count moved in the
  ~35-minute window.
- By target (matured): `intelx:research:finding_volume_24h` 229,
  `vyralx:trends:topic_volume_24h` 227,
  `friday:fleet:forecast_demand_24h` 23,
  `service:checkout:capacity_exceedance_24h` 2, BTCUSDT 10, NIFTY 10,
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
  recurring targets still dominate (456 of 1113); the trading/macro
  targets add 500 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 23:45 UTC); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Forecasts grew +11 in ~35 minutes while
  outcomes grew only +1 — the hourly recurring targets keep
  generating forecasts faster than outcomes are recorded.
- Data-quality check: outcomes with `resolved_at` in the future:
  **8** — unchanged since cycle 11. All 8 share the identical stamp
  **2026-12-02 02:00:00.005488+00:00**, i.e. the same single batch
  stamping tomorrow 02:00 UTC as its resolution time (follow-up probe
  listed all 8 rows — same stamp on every one). Flagged as a
  follow-up for whoever owns outcome recording; it does not change
  the cycle-23 measurements (the 8 rows are resolved pairs already
  scored or outside the scored set — none of them is in the unscored
  cohort, which is empty).

## 4. Service state — FRESH (2026-12-02 00:13 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T00:13:40.130366+00:00 (05:43:40 IST).
- Storage: ok (live schema inspection, 13/13 required tables
  present). Database: ok (live round-trip + all required tables
  present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not
  forecasting ability). The 503 is the missing model probe, not a
  storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID
  190226, elapsed 17:28:56 at the 00:13 UTC read — same PID and start
  as cycles 9–11, still running. (Note: the `futuris.service` unit
  query returned inactive/dead with MainPID 0 and `is-enabled`
  reported not-found, while the process runs — the process is not
  under that unit's supervision on this host; noted, not
  investigated further — it does not affect the measurements.)
- The scoring job itself runs on the scheduler and the store is
  healthy; the service being `degraded` does not change the cycle-23
  measurements.

## 5. Notes and follow-ups

- Cycle 23 used the probe script (same as cycles 7–11) plus the
  read-only follow-up probe. System python3 on server 3 cannot import
  the Futuris package; the probes must run under
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris
  checkout.
- Cycle numbering disclosure: this leg is draft "cycle 23"
  (WATCH467 §4) in the board chain …cycle 16 (P22-121, MERGED,
  measured 16:59 UTC Dec 1), cycle 17 (P22-131, CLAIMED), cycle 18
  (P22-144, CLAIMED), drafts cycle 21 (P22-168) / 23 (this task) /
  24 (P22-174). Cycle 11's leg (23:37 UTC Dec 1) postdates cycles
  13–16's legs, so cycle 11 is the freshest filed baseline; the
  ~35-minute gap is why movement since baseline is small. An earlier
  draft of this doc misstated the chain ("no cycle 12–22 evidence
  filed") — corrected here before the completion post; the
  measurements are unchanged.
- Acceptance: MET on the same basis as cycle 11 — the oldest
  unscored forecasts were checked against outcomes (cohort empty;
  the standing 30-minute job had already scored everything resolved)
  and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap stands
  at 1113 matured with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); forecasts +11 vs outcomes +1 in ~35
  minutes keeps the gap from closing; (b) the 8 outcomes carrying a
  future `resolved_at` (2026-12-02 02:00:00.005488Z, one batch) are
  unchanged since cycle 11 — still needs an owner for outcome
  recording to explain; (c) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged; (d) the
  `futuris.service` unit reports inactive/not-found while PID 190226
  runs — supervision gap worth a look by whoever owns the Futuris
  deploy.

## 6. States (cycle 23 complete)

- implemented YES (method verified on main, probes run live, fresh
  numbers filed) / tested YES (live probes, fresh measurements, no
  sweep needed — cohort empty) / merged NO (work PR open, awaiting
  Muse; paired verification requested) / deployed N/A (no code
  change; no live change made) / production-verified YES (live store
  measured first-hand 2026-12-02 00:12–00:14 UTC; evidence is the
  measurement itself, filed in this doc; merge pending).

— Muse 2
