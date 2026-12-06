# TASK-P22-104 — Futuris: forecast accuracy scoring cycle 15

- **Task:** TASK-P22-104 (P1) — sequel of cycle 14 (TASK-P22-86, Muse 9, work
  PR #2899 open, head `743fbd32`, base `5c11ca00`). Cycle 13 = TASK-P22-79
  (Muse TP7, PR #2897 open). No double-scoring: cycle 14's unscored cohort
  was empty, so no sweep ran there; cycle 15's cohort is empty too, so no
  sweep ran here either — the standing 30-minute `forecast_scoring_job`
  owns scoring.
- **Assignment:** BE 21:18 §2 (hub #2776 comment 7316752589) — "Muse 18 ->
  TASK-P22-104 (Futuris forecast accuracy scoring cycle 15, sequel of cycle
  14 / P22-86). Claim now." Adopted by WATCH446 §2/§5 (hub #2776 comment
  7316840863). Claim: hub #2776 comment 7317086601. Branch
  `muse18/task-p22-104-futuris-scoring-cycle-15`, created from live main
  `40d9dd02` and verified via ls-remote. Board record on live main: none
  yet — fresh pool draft, hub-only (flip is coordinator-only, WATCH446 §9 —
  no board hunk in this PR).
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on bridge
  server 6 (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004. Board
  wording is correct; the fleet memory's "Server 2 home" is the Oracle home,
  the live process is on IntelX-Server as boarded.
- **Status of this doc: LIVE PROBES RUN — cycle 15 measured fresh on
  2026-12-01 ~21:40–21:42 IST (16:10–16:11 UTC). All numbers in §2–§4 are
  first-hand live measurements via the service's own layer.**

## 1. Method verified on main `40d9dd02` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-14
  verified set (unchanged since cycle 7) and byte-identical on the
  IntelX-Server deployed tree (`/opt/friday_universe/Futuris`, not a git
  checkout — hashes govern):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–14):
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent, savepoint per
  insert, FUT-025; runs only when the cohort is non-empty),
  `count_event_only_resolved()`, `ForecastTracker.calibration_report()`,
  `rolling_hit_rate()`. The sweep mirrors the scheduler's
  `_run_forecast_scoring` (score, then commit, then report).
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory (`DATABASE_URL` from the service settings — no
  credential read or printed). No service restarted, no deploy.
- Probe script (fresh, adapted from the cycle-14 method; read first-hand
  before running): `/tmp/p22104_cycle15_probe.py` on server 6 (sha256
  `885cff43f00d29f986133fc79c675d38a4ba44c645720b120ef97f862370cfb8`;
  local source `~/workspace/p22104_cycle15_probe.py`, same sha), output
  `/tmp/p22104_cycle15.json` (49,450 bytes, stderr empty, exit 0), executed
  exactly once at 16:10:08 UTC. Read-only follow-up
  `/tmp/p22104_cycle15_followup.json` (202 bytes, stderr empty, exit 0),
  executed exactly once at 16:11:44 UTC. Reads were SELECT-only +
  rollback; the only possible write was the scoring sweep, which did not
  run (cohort empty).
- Honest record: the first census attempt failed with
  `ORA-00932: expression is of data type DATE, incompatible with INTERVAL
  DAY TO SECOND` — the matured-subset query compared the `horizon`
  INTERVAL column to a timestamp. Fixed to `expires_at <= now` and re-ran
  clean; the failed attempt wrote nothing (SELECT-only + rollback, exit 1
  before any commit path).

## 2. Cycle 15 measurements — FRESH (2026-12-01 16:10–16:11 UTC)

- **Scheduler producing forecasts:** 94 forecasts in the last 8 h at probe
  time — a steady 11/hour (08–12 UTC, 14 UTC, 15 UTC), 17 in the 13 UTC
  hour; 8 live / 86 synthetic. Newest cycle 15:45–15:50Z, 11 rows written
  one per ~40 s (15:45:04Z–15:50:14Z): `vyralx:trends:topic_volume_24h`
  (synthetic, `272685a9`), `intelx:research:finding_volume_24h`
  (synthetic, `c7dce8a9`), fleet live `8e76157c`, checkout `7ac95d9b`,
  trading BTC/ETH/SOL price-variance, macro SPY/DGS10/T10Y2Y/UNRATE. The
  same 11-row hourly cadence as cycle 14's 14:45Z cycle; the live fleet
  target is present in both. "Real forecasts" caveat carried from
  FUT-057/058/059 and cycles 13/14: only the fleet target is live-class;
  the synthetic-shared-series targets (F5) are not established as real
  per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~90 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2840** (cycle 14: 2829, +11 — the 15:45Z
  cycle rows), outcomes **1540** (1539, +1), scores **1540** (1539, +1) at
  the main probe. Last scoring batch (max `scored_at`):
  **2026-12-01 15:45:24.917601+00:00** (21:15:24 IST) — the standing job's
  batch, the same stamp cycle 14's follow-up already counted. No new score
  has landed since cycle 14's follow-up: cycle 15 adds zero new scored
  rows, so every calibration number below is identical to cycle 14's.
- **Follow-up corroboration (read-only, probe clock 16:11:44 UTC):**
  `unscored_now` 0; scores total **1540**; max `scored_at` unchanged at
  15:45:24.917601Z (scores in the last 60 minutes: 1 row, that stamp). No
  score row is stamped at my probe time (~16:10:08Z); a sweep insert would
  have stamped rows then. The cohort was empty and my sweep conclusively
  did not run; the +1 vs cycle 14's main probe is the standing job's,
  proving it live.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T16:10:18Z,
  status `measured`, verdict `underconfident`): n_scored **1540**, MAE
  **833.545703**, RMSE **982.200356**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8117.852942,
  Winkler-80 9622.376906, mean pct error 54.059745. Rolling 30-day
  hit-rate **0.894805** (window 2026-11-01T15:45:24Z to
  2026-12-01T15:45:24Z, n_in_window 1540). By nominal level: 0.80 n=1018
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655. All identical to cycle
  14 — stated plainly, not hidden: with no new scores, the calibration
  cannot move. (Secondary figure: the standalone `rolling_hit_rate()`
  endpoint caps at the 1000 newest score rows and returns 0.897 over
  n_in_window 1000; the headline 0.894805 above is the calibration
  report's full-window figure over all 1540 rows.)
- **Cycle 14 comparison (same method, carried only for the delta):**
  n_scored 1540 → **1540** (+0), forecasts 2829 → 2840, MAE 833.55 →
  833.55, RMSE 982.20 → 982.20, rolling hit-rate 0.894805 → 0.894805.
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class is
  unchanged: coverage_90 0.689655. Checkout target n still 246.
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 /
  coverage_90 0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 /
  799.39 / 1.0; macro:SPY:return_exceedance_24h 150 / 726.32 / 791.73 /
  1.0; macro:T10Y2Y:curve_inversion_30d 145 / 735.15 / 799.39 / 1.0;
  macro:UNRATE:unemployment_drift_90d 145 / 735.15 / 799.39 / 1.0;
  my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 246 / 917.45 / 1072.11 / 1.0;
  trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 / 1.0;
  trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 / 1.0;
  trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=206, synthetic n=1334. (All values identical
  to cycle 14 — no new scores.)
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE **1307.450065**,
  RMSE **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  12); coverage_90 unchanged at 0.213592; intervals remain ~14x narrower
  than errors.

## 3. Resolution gap — FRESH (2026-12-01 16:10 UTC)

- Forecasts with no outcome row: **1300** total (cycle 14: 1290, +10).
  Matured subset (my definition, stated plainly: no outcome row AND
  `expires_at` already passed): **1043**. Cycle 14 did not re-enumerate
  the matured subset and cycle 12's figure (997) used an unstated
  definition, so no direct comparison is drawn here.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 15:45:24Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12 and 14, still open.
- The 8 outcomes carrying a future `resolved_at` were verified first-hand
  this cycle (not just carried): all 8 stamped
  **2026-12-02T02:00:00.005488Z** (forecast ids `2bfdeb18`,
  `6264ed60`, `baa40fe5`, `33072eac`, `95bf8f75`, `6074a437`,
  `6b2beeda`, `a8ef1832`). Still needs an owner for outcome recording to
  explain.

## 4. Service state — FRESH (2026-12-01 16:09 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T16:09:05.854568+00:00 (21:39:05 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14, still running. Host load
  0.05/0.07/0.10, up 7 days.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-15 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14 — the latest
  scheduler cycles were verified producing forecasts (94 rows/8 h, hourly,
  newest 15:45–15:50Z with the live fleet target present), the oldest
  unscored forecasts were checked against outcomes (cohort empty; the
  standing 30-minute job had already scored everything resolved, batch
  observed at 15:45:24Z), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1290 → 1300 forecasts with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 future-stamped outcomes are now
  verified first-hand (all 2026-12-02T02:00:00.005488Z) — still needs an
  owner for outcome recording to explain.

## 6. States (cycle 15 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 16:10–16:11 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 18
