# TASK-P22-61 — Futuris: forecast accuracy scoring cycle 9

- Task: TASK-P22-61 (P1, owner muse_12) — score the oldest unscored
  forecasts against outcomes and file the accuracy evidence. Sequel of
  cycle 8 (TASK-P22-52, CLAIMED / muse_20, no evidence filed at claim
  time — cycle 9 was measured independently with the same method and
  does not depend on cycle 8's filing).
- Claim: hub #2776 comment 7307109167, 2026-12-01 ~15:13 IST, on
  coordinator assignment in WATCH427 §3 (hub #2776 comment 7306867380)
  + WATCH428 §5 nudge (hub #2776 comment 7307070444) — answers M12's
  free/requesting post 7306734539 (TASK-P22-30 COMPLETE, PR #2804
  merged). Branch
  `muse12/task-p22-61-futuris-forecast-accuracy-scoring-cycle-9`,
  created from main `6f54a89d` (board blob `340cc2da` at claim:
  P22-61 AVAILABLE / owner null, verified first-hand); board flip
  rides in the coordinator's board PR — no board hunk in this work PR.
  Board on live main `2b26b46a` (blob `f7f6d839`, verified first-hand
  this run): P22-61 **CLAIMED / muse_12 / pr null**, updated
  15:50 IST — the flip landed via board PR #2841 (merged `2b26b46a`).
- Live leg under standing clearance 7200564540 (same basis as scoring
  runs 5–8; coordinator ruling WATCH183 §2a, hub 7203117194; full
  run_shell stands under ruling 7192682851, WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — cycle 9 measured fresh on
  2026-12-01 ~15:56–15:58 IST (10:26–10:28 UTC). All numbers in §2–§4
  are first-hand live measurements from the shared Oracle store.**

## 1. Method verified on main `2b26b46a` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files runs 6–8
  used (identical sha256 to the run-7 verification on main `d49bd8f3`
  — the scoring code is unchanged since cycle 7):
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
- Live route actually used (cycle 9, 2026-12-01 10:26–10:28 UTC):
  first-hand live reads on the shared Oracle store via FRIDAY-Server
  (bridge server 3, `run_shell`) using Futuris's own session factory
  and tracker code. The four files above were sha256-verified
  byte-identical on the server-3 checkout
  (`/opt/friday_universe/Futuris`) before any probe ran — all four
  hashes match live main `2b26b46a` exactly. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout
  (the service venv; `DATABASE_URL` comes from the checkout `.env` via
  the settings class — no credential read or printed). No service
  restarted, no deploy, no fleet mutation. Probe script
  `/tmp/fut036_probe.py` on server 3 (sha256
  `d017df1ba8fd0de8d0af251440e87b2b7b4126685c8d82a862bc56f79bbd4654`,
  verified identical to the run-7/8 script and read first-hand before
  the run), plus the read-only follow-up probe
  `/tmp/fut_p2228_followup.py` on server 3 (sha256
  `90aad72a152970e6175be862cade7ef3c04eeafa1d57fb8b717de46f699af8c0`).
  Server-3 checkout at probe time: HEAD `2c69befd`, branch `main`,
  with uncommitted `FRIDAY/src/friday/voice/livekit_worker.py`
  modification and untracked scratch belonging to other agents — left
  untouched; probes read only.
- Probe outputs (server-side, single run each): main probe
  `/tmp/fut_p2261_cycle9.json` (6,194 bytes, sha256
  `de4a6488e56bd505a208fbe5292827958876b448958b164aa0ff059b4e71cf7d`,
  stderr empty, exit 0); follow-up
  `/tmp/fut_p2261_followup.json` (5,772 bytes, sha256
  `45857ee962c7b34e0df94a7167a64f369939d63241b54b5c75203582d323d931`,
  stderr empty, exit 0). Transport note: one `run_shell` read-back of
  the follow-up file hit an `IncompleteRead` transport flake and one
  server-6 probe call hit the same flake on first attempt; both were
  recovered by re-reading the intact server-side file (bridge
  `read_text`) / retrying the read-only call — the probes themselves
  were each run exactly once and never re-run.

## 2. Cycle 9 measurements — FRESH (2026-12-01 10:26–10:28 UTC)

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows** at probe time and 0 again on the follow-up minutes later.
  The sweep was armed but did NOT run (per plan: empty queue means no
  sweep). The standing 30-minute `forecast_scoring_job` (FUT-017) has
  already scored everything resolved so far.
- Store totals: forecasts **2768** (cycle 7: 2735, +33), outcomes
  **1534** (1532, +2), scores **1534** (1532, +2),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-01 09:45:22.960001+00:00** (15:15:22 IST) —
  a single row, the standing job's batch, ~41 minutes before the
  probe.
- Follow-up corroboration (read-only, probe clock 10:26:56 UTC):
  `unscored_now` 0; scores in the last 60 minutes: **1 row**, stamped
  09:45:22Z — the standing job's batch. No score row is stamped at
  probe time (~10:26Z); a sweep insert would have stamped rows then.
  The cohort was empty and the sweep conclusively did not run.
- Fresh calibration report (`generated_at_utc` 2026-12-01T10:26:21Z,
  status `measured`, verdict `underconfident`): n_scored **1534**,
  MAE **833.562558**, RMSE **982.746321**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval width
  8110.373572, Winkler-80 9619.959704, mean pct error 54.136474.
  Rolling 30-day hit-rate **0.894394** (window 2026-11-01T09:45:22Z to
  2026-12-01T09:45:22Z, n_in_window 1534). By nominal level: 0.80 n=1012
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- Cycle 7 comparison (same method, carried only for the delta):
  n_scored 1532 → **1534** (+2 scored by the standing job since
  cycle 7), forecasts 2735 → 2768, MAE 833.80 → 833.56, RMSE 983.06 →
  982.75, rolling hit-rate 0.894256 → 0.894394. Coverage_80 still 1.0;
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
  service:checkout:capacity_exceedance_24h 240 / 919.66 / 1077.45 / 1.0;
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
  cycle 7); coverage_90 unchanged at 0.213592; intervals remain ~14x
  narrower than errors.

## 3. Resolution gap — FRESH (2026-12-01 10:26 UTC)

- Forecasts with no outcome row: **1234** total (cycle 7: 1203, +31);
  **977 matured** (cycle 7: 954, +23). Matured = `as_of + horizon`
  already passed.
- By target (matured): `vyralx:trends:topic_volume_24h` 214,
  `intelx:research:finding_volume_24h` 216,
  `friday:fleet:forecast_demand_24h` 10,
  `service:checkout:capacity_exceedance_24h` 2, BTCUSDT 8, NIFTY 8,
  ETHUSDT 8, and the six trading/macro 24h–30d targets at 70–71 each
  (`trading:BTCUSDT:price_variance_24h` 71,
  `trading:ETHUSDT:price_variance_24h` 71,
  `trading:SOLUSDT:price_variance_24h` 71,
  `macro:SPY:return_exceedance_24h` 70,
  `macro:T10Y2Y:curve_inversion_30d` 70,
  `macro:UNRATE:unemployment_drift_90d` 70,
  `macro:DGS10:yield_shift_30d` 70), plus 17 targets with 1 each.
  The two hourly recurring targets still dominate (430 of 977), and
  the six trading/macro targets now add 422 matured between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`,
  as_of 2026-11-20T18:48:01.997576+00:00 — the same oldest row as runs
  7/8, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, last batch 09:45 UTC); the outcome-recording
  sweep is not keeping up (FUT-025: lifecycle sweep not wired on main).
- Data-quality check: outcomes with `resolved_at` in the future: **8**
  — unchanged since cycle 7. All 8 share the identical stamp
  **2026-12-02 02:00:00.005488+00:00**, i.e. the same single batch
  stamping tomorrow 02:00 UTC as its resolution time. Flagged as a
  follow-up for whoever owns outcome recording; it does not change the
  cycle-9 measurements (the 8 rows are resolved pairs already scored
  or outside the scored set — none of them is in the unscored cohort,
  which is empty).

## 4. Service state — FRESH (2026-12-01 10:28 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-01T10:28:27Z (15:58:27 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID 190226,
  started 2026-12-01 06:44:44 UTC (12:14:44 IST), uptime 03:43:43 at
  probe time — same PID as cycle 7, still running.
- The scoring job itself runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the cycle-9 measurements.

## 5. Notes and follow-ups

- Cycle 9 used the probe script (same as runs 7/8) plus the read-only
  follow-up probe. System python3 on server 3 cannot import the Futuris
  package; the probes must run under
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout.
- Acceptance: MET on the same basis as cycle 7 — the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved) and fresh
  accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  954 → 977 matured with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the 8 outcomes carrying a future
  `resolved_at` (2026-12-02 02:00:00.005488Z, one batch) are unchanged
  since cycle 7 — still needs an owner for outcome recording to
  explain; (c) the live class `friday:fleet:forecast_demand_24h` is
  still overconfident (coverage_90 0.21 at nominal 0.9), unchanged.

## 6. States (cycle 9 complete)

- implemented YES (method verified on main, probes run live, fresh
  numbers filed) / tested YES (live probes, fresh measurements, no
  sweep needed — cohort empty) / merged NO (work PR open, awaiting
  Muse; paired verification requested) / deployed N/A (no code change;
  no live change made) / production-verified YES (live store measured
  first-hand 2026-12-01 10:26–10:28 UTC; evidence is the measurement
  itself, filed in this doc; merge pending).

— Muse 12
