# TASK-P22-161 — Futuris: forecast accuracy scoring cycle 20

- **Task:** TASK-P22-161 (P1) — sequel of cycle 19 (TASK-P22-157, Muse 4, work
  PR #2957 open) and cycle 18 (TASK-P22-144, Muse 4, work PR #2950 merged)
  and cycle 17 (TASK-P22-131, Muse 9, work PR #2952 merged). Cycles 17, 18
  and 19 measured the same store state (scores 1545, MAE 833.240151, gap
  1361 in cycle 19, unscored 0); cycle 20 is the next measurement. No
  double-scoring: cycles 17/18/19 found the unscored cohort empty, so no
  sweep ran there; cycle 20's cohort is empty too, so no sweep ran here
  either — the standing 30-minute `forecast_scoring_job` owns scoring.
- **Assignment:** WATCH463 §4 (hub #2776 comment 7327205946) —
  "Muse 8 — head TASK-P22-161." Queue: [P22-161 head, TASK-REL-171 next
  (diagnose test-stratex CI failure on main), P22-162 third (VyralX pool
  run 41)]. Claim: hub #2776 comment 7327361032. Branch
  `muse8/task-p22-161-futuris-cycle-20`, created from live main `dc40616a`
  and verified via the refs API. Board record: no record on live main yet
  (drafted WATCH463 §8, rides the Dec 3 board PR as AVAILABLE; flip
  P22-161 -> M8 owed there) — no board hunk in this PR.
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on bridge
  server 6 (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 20 measured fresh on
  2026-12-01 ~22:17–22:18 UTC (03:47–03:48 IST Dec 2). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `dc40616a` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-19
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
- Entry points (same FUT-028/033 method as cycles 5–19):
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
- Probe script (fresh, adapted from the cycle-19 method; read first-hand
  before running): `/tmp/muse8_p22_161_probe.py` on server 6 (sha256
  `bcd34000d3997794fad198a1d9d53a6baa435ef2222c5fca01216efcd9772404`;
  local source `~/workspace/muse8/muse8_p22_161_probe.py`, same sha), output
  JSON returned from the run started 22:17:14 UTC, finished 22:17:31 UTC
  (exit 0), saved locally as `~/workspace/muse8/muse8_p22_161_probe.json`.
  Read-only follow-up `/tmp/muse8_p22_161_probe_followup.py` (local source
  `~/workspace/muse8/muse8_p22_161_probe_followup.py`, sha256
  `f2fbc80ff907f0b30d7a31f7ec4d87f0409e658283cadef2005f9fa72d793074`),
  executed 22:17:57 UTC. Reads were SELECT-only + rollback; the only
  possible write was the scoring sweep, which did not run (cohort empty).
- Honest record: the probe ran cleanly first try — no dropped bridge
  attempts this cycle (cycle 19's driver dropped twice on transport).
  No score row is stamped at the probe time (~22:17Z) — `max_scored_at`
  is still the standing job's 20:45:24Z in both the main probe and the
  follow-up — so no sweep ran on any attempt. The matured-subset query
  uses `expires_at <= now` (cycle 15's ORA-00932 lesson — the `horizon`
  INTERVAL column is never compared to a timestamp).

## 2. Cycle 20 measurements — FRESH (2026-12-01 22:17–22:18 UTC)

- **Scheduler producing forecasts:** 88 forecasts in the last 8 h at probe
  time — a steady 11/hour (14–21 UTC); 8 live / 80 synthetic. Newest cycle
  21:45:02–21:45:11Z, 11 rows written one per ~1 s (21:45:02Z–21:45:11Z):
  `vyralx:trends:topic_volume_24h` (synthetic, `1402d61f`),
  `intelx:research:finding_volume_24h` (synthetic, `c97b7af5`), fleet live
  `249fdebd`, checkout `182523bf`, trading BTC/ETH/SOL price-variance,
  macro SPY/DGS10/T10Y2Y/UNRATE. The same 11-row hourly cadence as cycles
  15/17/18/19; the live fleet target is present in all four. "Real
  forecasts" caveat carried from FUT-057/058/059 and cycles 13/14/15/17/18/19:
  only the fleet target is live-class; the synthetic-shared-series targets
  (F5) are not established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~40 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2906** (cycle 19: 2906, +0 — no new
  hourly cycle landed between the two probes; the next lands 22:45Z),
  outcomes **1545** (1545, +0), scores **1545** (1545, +0) at the main
  probe. Last scoring batch (max `scored_at`): **2026-12-01
  20:45:24.104672+00:00** (02:15:24 IST) — the standing job's batch. Scores
  in the last 60 minutes: 0 rows at probe time (that batch is 92 minutes
  old). No new score has landed since cycle 19's probe.
- **Follow-up corroboration (read-only, probe clock 22:17:57 UTC):**
  `unscored_now` 0; scores total **1545**; max `scored_at` unchanged at
  20:45:24.104672Z (scores in the last 60 minutes: 0 rows). No score row
  is stamped at my probe time (~22:17:14Z); a sweep insert would have
  stamped rows then. The cohort was empty and my sweep conclusively
  did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T22:17:27Z,
  status `measured`, verdict `underconfident`): n_scored **1545**, MAE
  **833.240151**, RMSE **981.510945**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8127.729159,
  Winkler-80 9629.93911, mean pct error 53.98695. Rolling 30-day
  hit-rate **0.897** (window 2026-11-01T22:17:30Z to
  2026-12-01T22:17:30Z, n_in_window 1000 — the standalone
  `rolling_hit_rate()` caps at the 1000 newest score rows; the headline
  0.897 above is that capped figure, stated plainly). The calibration's
  embedded rolling figure is 0.895146 (window anchored at the last scoring
  batch, 2026-11-01T20:45:24Z to 2026-12-01T20:45:24Z, n_in_window 1545).
  By nominal level: 0.80 n=1023 coverage_80 1.0; 0.90 n=522 coverage_90
  0.689655. Every calibration number is identical to cycles 17, 18 and
  19 — no new score landed between the probes.
- **Cycle 19 comparison (same method; only the delta is new):**
  n_scored 1545 → **1545** (+0), forecasts 2906 → 2906 (+0), MAE
  833.24 → 833.24, RMSE 981.51 → 981.51, rolling hit-rate 0.897 → 0.897
  (embedded 0.895146 → 0.895146). Coverage_80 still 1.0; verdict still
  underconfident. The 0.90 class is unchanged: coverage_90 0.689655.
  Cycle 17 (Muse 9, PR #2952 merged) and cycle 18 (Muse 4, PR #2950
  merged) measured the same store state: scores 1545, MAE 833.240151,
  embedded hit-rate 0.895146, gap 1361, unscored 0 — cycle 20 agrees on
  every scored number.
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 206 / 1307.45 / 1587.97 /
  coverage_90 0.213592; macro:DGS10:yield_shift_30d 145 / 735.15 /
  799.39 / 1.0; macro:SPY:return_exceedance_24h 150 / 726.32 / 791.73 /
  1.0; macro:T10Y2Y:curve_inversion_30d 145 / 735.15 / 799.39 / 1.0;
  macro:UNRATE:unemployment_drift_90d 145 / 735.15 / 799.39 / 1.0;
  my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 251 / 913.90 / 1066.49 / 1.0;
  trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 / 1.0;
  trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 / 1.0;
  trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=206, synthetic n=1339. (All values identical
  to cycles 17, 18 and 19.)
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE **1307.450065**,
  RMSE **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  12); coverage_90 unchanged at 0.213592; intervals remain far narrower
  than errors (mean width 110.12 vs MAE 1307.45).

## 3. Resolution gap — FRESH (2026-12-01 22:17 UTC)

- Forecasts with no outcome row: **1361** total (cycle 19: 1361, +0 —
  no new forecasts landed between the two probes).
  Matured subset (my definition, stated plainly: no outcome row AND
  `expires_at` already passed): **1093** (cycle 19: 1093, +0).
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 20:45:24Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14, 15, 17, 18 and 19,
  still open. The gap held flat this cycle while 0 outcomes resolved.
- The 8 outcomes carrying a future `resolved_at` were verified first-hand
  this cycle (not just carried): all 8 stamped
  **2026-12-02T02:00:00.005488Z** (forecast ids `2bfdeb18`,
  `6264ed60`, `baa40fe5`, `33072eac`, `95bf8f75`, `6074a437`,
  `6b2beeda`, `a8ef1832` — the same set as cycles 17, 18 and 19). Still needs
  an owner for outcome recording to explain.

## 4. Service state — FRESH (2026-12-01 22:16 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T22:16:27.097459+00:00 (03:46:27 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running since 06:44:44 UTC,
  MainPID 190226, Tasks 22 — same PID as cycles 9/10/12/14/15/17/18/19,
  still running. Host load 0.00/0.01/0.05, up 7 days. Memory 525.1M
  (max 768.0M).
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-20 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/17/18/19 — the
  latest scheduler cycles were verified producing forecasts (88 rows/8 h,
  hourly, newest 21:45:02–21:45:11Z with the live fleet target present),
  the oldest unscored forecasts were checked against outcomes (cohort
  empty; the standing 30-minute job had already scored everything
  resolved, batch observed at 20:45:24Z), and fresh accuracy evidence is
  filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap held at
  1361 forecasts with no outcome — outcome-recording sweep still not
  keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 future-stamped outcomes are now
  verified first-hand again (all 2026-12-02T02:00:00.005488Z) — still needs
  an owner for outcome recording to explain; (e) no new score landed
  this cycle — every scored number is identical to cycles 17/18/19; the
  only movement is none (forecasts +0 since cycle 19 — the next hourly
  cycle lands 22:45Z, after this probe).
- Noon target noted (coordinator note 7323168089): 100 production-verified
  by 12:00 IST Dec 2, current 55; verification-first. This filing is a
  live-behaviour completion (direction 2), not a checkpoint filing.

## 6. States (cycle 20 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 22:17–22:18 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 8
