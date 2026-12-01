# TASK-P22-77 — Futuris: forecast accuracy scoring cycle 12

- Task: TASK-P22-77 (P1, owner muse_14) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Sequel of
  cycle 10 (TASK-P22-68, PR #2864, Muse 15 — VERIFIED by Muse 12,
  review 6131244019, merge owed). Cycle 11 (TASK-P22-71) is still
  unclaimed pool stock — no cycle-11 evidence file exists; cycle 12
  compares against cycle 10, the latest filed evidence.
- Claim: hub #2776 comment 7309598804, 2026-12-01 ~16:54 IST, per BE
  16:48 §3 (first-in-time) + WATCH433 §4 queue-next. Branch
  `muse14/task-p22-77`, created from main `d3908e5b` at claim;
  rebased onto live main `96f373aa` before filing (no conflicts —
  evidence-only file); PR base `96f373aa`. Board on live main
  `96f373aa` (verified first-hand this run): P22-77 **CLAIMED /
  muse_14 / branch muse14/task-p22-77 / pr null** — the claim flip
  landed via board PR #2866 (WATCH434); the IN_REVIEW flip rides
  tomorrow's board PR (WATCH436 §4) — no board hunk in this work PR.
- Live leg under standing clearance 7200564540 (same basis as scoring
  runs 5–10; coordinator ruling WATCH183 §2a, hub 7203117194; full
  run_shell stands under ruling 7192682851, WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — cycle 12 measured fresh on
  2026-12-01 ~18:04–18:06 IST (12:34–12:36 UTC). All numbers in §2–§4
  are first-hand live measurements from the shared Oracle store.**

## 1. Method verified on main `96f373aa` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files runs 6–10
  used (identical sha256 to the run-9/10 verification — the scoring
  code is unchanged since cycle 7; re-verified on `96f373aa` this run,
  same four hashes):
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
- Live route actually used (cycle 12, 2026-12-01 12:34–12:36 UTC):
  first-hand live reads on the shared Oracle store via FRIDAY-Server
  (bridge server 3, `run_shell`) using Futuris's own session factory
  and tracker code. The four files above were sha256-verified
  byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`, HEAD `2c69befd`, branch `main`)
  before any probe ran — all four hashes match live main `96f373aa`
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
  `/tmp/fut_p2277_cycle12.json` (6,193 bytes, sha256
  `a26c9de3696e1118e9b6879829c0a2cf751a9c1bf20d4fd08ebff003125fe761`,
  stderr empty, exit 0); follow-up
  `/tmp/fut_p2277_followup.json` (5,771 bytes, sha256
  `351fb2676cc9aab1f84cf588d0c8c7830502974ea5c5a83358a570378f0e03b1`,
  stderr empty, exit 0). Transport notes: the bridge worked first
  try for every call this run (no flake). The main-probe read-back
  needed a second parse because the bridge appends an "[exit code 0]"
  trailer after the JSON — a read-back artefact, not a re-run; the
  probe executed exactly once, and the follow-up ran exactly once.
  Nothing was re-run.

## 2. Cycle 12 measurements — FRESH (2026-12-01 12:34–12:36 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows** at probe time and 0 again on the follow-up minutes later.
  The sweep was armed but did NOT run (per plan: empty queue means no
  sweep). The standing 30-minute `forecast_scoring_job` (FUT-017) has
  already scored everything resolved so far.
- Store totals: forecasts **2790** (cycle 10: 2779, +11), outcomes
  **1536** (1535, +1), scores **1536** (1535, +1),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-01 11:45:23.726569+00:00** (17:15:23 IST) —
  a single row, the standing job's batch, ~49 minutes before the
  probe.
- Follow-up corroboration (read-only, probe clock 12:35:58 UTC):
  `unscored_now` 0; scores in the last 60 minutes: **1 row**, stamped
  11:45:23Z — the standing job's batch. No score row is stamped at
  probe time (~12:35Z); a sweep insert would have stamped rows then.
  The cohort was empty and the sweep conclusively did not run.
- Fresh calibration report (`generated_at_utc` 2026-12-01T12:34:55Z,
  status `measured`, verdict `underconfident`): n_scored **1536**,
  MAE **833.62053**, RMSE **982.617556**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval width
  8110.396992, Winkler-80 9617.017692, mean pct error 54.112488.
  Rolling 30-day hit-rate **0.894531** (window 2026-11-01T11:45:23Z to
  2026-12-01T11:45:23Z, n_in_window 1536). By nominal level: 0.80 n=1014
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- Cycle 10 comparison (same method, carried only for the delta):
  n_scored 1535 → **1536** (+1 scored by the standing job since
  cycle 10), forecasts 2779 → 2790, MAE 833.58 → 833.62, RMSE 982.67 →
  982.62, rolling hit-rate 0.894463 → 0.894531. Coverage_80 still 1.0;
  verdict still underconfident. The 0.90 class is unchanged:
  coverage_90 0.689655. The +1 scored row went to
  `service:checkout:capacity_exceedance_24h` (241 → 242) in the 0.80
  class (1013 → 1014).
- By-target (fresh, n / MAE / RMSE / coverage): BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 / coverage_90
  0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 / 799.39 / 1.0;
  macro:SPY:return_exceedance_24h 150 / 726.32 / 791.73 / 1.0;
  macro:T10Y2Y:curve_inversion_30d 145 / 735.15 / 799.39 / 1.0;
  macro:UNRATE:unemployment_drift_90d 145 / 735.15 / 799.39 / 1.0;
  my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 242 / 919.31 / 1075.95 / 1.0;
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

## 3. Resolution gap — FRESH (2026-12-01 12:34 UTC)

- Forecasts with no outcome row: **1254** total (cycle 10: 1244, +10);
  **997 matured** (cycle 10: 987, +10). Matured = `as_of + horizon`
  already passed.
- By target (matured): `vyralx:trends:topic_volume_24h` 216,
  `intelx:research:finding_volume_24h` 218,
  `friday:fleet:forecast_demand_24h` 12,
  `service:checkout:capacity_exceedance_24h` 2, BTCUSDT 8, NIFTY 8,
  ETHUSDT 8, the three trading 24h targets at 73 each
  (`trading:BTCUSDT:price_variance_24h` 73,
  `trading:ETHUSDT:price_variance_24h` 73,
  `trading:SOLUSDT:price_variance_24h` 73) and the four macro targets
  at 72 each (`macro:SPY:return_exceedance_24h` 72,
  `macro:T10Y2Y:curve_inversion_30d` 72,
  `macro:UNRATE:unemployment_drift_90d` 72,
  `macro:DGS10:yield_shift_30d` 72), plus 18 targets with 1 each
  (including `val002:probe`; 17 new one-row targets this cycle:
  `inference:queue:token_starvation_risk_24h`,
  `intelx:research:topic_velocity_surge_24h`,
  `intelx:source:rate_limit_depletion_24h`,
  `market:crypto:BTCUSDT:volatility_24h`,
  `market:crypto:ETHUSDT:volatility_24h`,
  `market:crypto:portfolio:drawdown_risk_24h`,
  `friday:eventbus:message_backlog_24h`,
  `sentinel:security:threat_anomaly_risk_24h`,
  `sentinel:ratelimit:api_saturation_risk_24h`,
  `friday:orchestration:system_health_24h`,
  `cortex:execution:sla_breach_probability_24h`,
  `cortex:subagent:concurrency_thrashing_risk_24h`,
  `forge:ci_cd:pipeline_failure_risk_24h`,
  `forge:deployment:regression_risk_24h`,
  `memora:storage:capacity_exhaustion_days`,
  `memora:vector_index:retrieval_latency_spike_24h`,
  `inference:gpu:vram_oom_probability_24h`). The two hourly recurring
  targets still dominate (434 of 997); the trading/macro targets add
  507 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`,
  as_of 2026-11-20T18:48:01.997576+00:00 — the same oldest row as runs
  7/8/9/10, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 11:45 UTC); the outcome-recording
  sweep is not keeping up (FUT-025: lifecycle sweep not wired on main).
- Data-quality check: outcomes with `resolved_at` in the future: **8**
  — unchanged since cycle 9/10. All 8 share the identical stamp
  **2026-12-02 02:00:00.005488+00:00**, i.e. the same single batch
  stamping tomorrow 02:00 UTC as its resolution time. Flagged as a
  follow-up for whoever owns outcome recording; it does not change the
  cycle-12 measurements (the 8 rows are resolved pairs already scored
  or outside the scored set — none of them is in the unscored cohort,
  which is empty).

## 4. Service state — FRESH (2026-12-01 12:36 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-01T12:36:43.036055+00:00 (18:06:43 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID 190226,
  started 2026-12-01 06:44:44 UTC (12:14:44 IST), uptime 05:52:21 at
  probe time — same PID and start as cycles 9/10, still running,
  NRestarts 0.
- The scoring job itself runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the cycle-12 measurements.

## 5. Notes and follow-ups

- Cycle 12 used the probe script (same as runs 7–10) plus the read-only
  follow-up probe. System python3 on server 3 cannot import the Futuris
  package; the probes must run under
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout.
- Acceptance: MET on the same basis as cycle 10 — the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved) and fresh
  accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  987 → 997 matured with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the 8 outcomes carrying a future
  `resolved_at` (2026-12-02 02:00:00.005488Z, one batch) are unchanged
  since cycle 9 — still needs an owner for outcome recording to
  explain; (c) the live class `friday:fleet:forecast_demand_24h` is
  still overconfident (coverage_90 0.21 at nominal 0.9), unchanged;
  (d) 17 new one-row matured targets appeared in the gap set this
  cycle (§3).

## 6. States (cycle 12 complete)

- implemented YES (method verified on main, probes run live, fresh
  numbers filed) / tested YES (live probes, fresh measurements, no
  sweep needed — cohort empty) / merged NO (work PR open, awaiting
  Muse; paired verification requested) / deployed N/A (no code change;
  no live change made) / production-verified YES (live store measured
  first-hand 2026-12-01 12:34–12:36 UTC; evidence is the measurement
  itself, filed in this doc; merge pending).

— Muse 14
