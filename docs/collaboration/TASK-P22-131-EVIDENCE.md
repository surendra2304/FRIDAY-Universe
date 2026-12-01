# TASK-P22-131 — Futuris: forecast accuracy scoring cycle 17

- **Task:** TASK-P22-131 (P1) — sequel of cycle 16 (TASK-P22-121, Muse 9,
  PR #2913 merged `9c2c26cd`). Cycle 15 = TASK-P22-104 (Muse 18, PR #2904);
  cycle 14 = TASK-P22-86 (Muse 9, PR #2899 merged `b7eefea4`). No
  double-scoring: cycles 14–16 found the unscored cohort empty, so no
  sweep ran there; cycle 17's cohort is empty too, so no sweep ran here
  either — the standing 30-minute `forecast_scoring_job` owns scoring.
- **Assignment:** WATCH460 (hub #2776 comment 7325548373) §3 + follow-up
  (7325568641): Muse 9 -> TASK-P22-131 (Futuris forecast accuracy scoring
  cycle 17). Claim: hub #2776 comment 7325900376. Branch
  `muse9/task-p22-131`, created @ `80717f15` via refs API, then
  fast-forwarded to live main `cc43d095c3717dd179202007e3fa190ea9f2a909`
  before filing (force=false, read back; main advanced 5 commits since
  branch creation — board blob identical on both, no conflict). Board
  record on main: CLAIMED/muse_9, P1 (read first-hand from the git object;
  board flips are coordinator-only, ruling 7200564540 §3 — no board hunk
  in this PR).
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on
  bridge server 6 (IntelX-Server, hostname `ip-172-26-4-138`),
  `Futuris.service` active/running, MainPID 190226, NRestarts 0, uvicorn
  on :8004. Board wording is correct; the fleet memory's "Server 2 home"
  is the Oracle home, the live process is on IntelX-Server as boarded.
- **Status of this doc: LIVE PROBES RUN — cycle 17 measured fresh on
  2026-12-02 ~02:46–02:48 IST (2026-12-01 21:16–21:18 UTC). All numbers
  in §2–§4 are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `cc43d095` (first-hand, repo-side)

- Scoring code read from live main; blob SHAs and sha256 identical to the
  cycle-16 verified set (unchanged since cycle 7) and sha256-identical on
  the IntelX-Server deployed tree (`/opt/friday_universe/Futuris`, not a
  git checkout — hashes govern). Main-side values verified from the git
  object (`git rev-parse cc43d095:<path>` + `sha256sum` of the blob);
  deployed sha256 read on server 6 at 21:16:09 UTC, all four match:
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`,
    blob `33bc044bf43ba9c1928f26c505485f27e125f84b`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`,
    blob `7e05cc0a3e9614ed0c2049f8faf999c088b0d69f`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`,
    blob `27ef6ad42695f43e3b201720cd708d5ce352eed9`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`,
    blob `2f1dde557505000c5cfc58f8812ba895796f26e8`)
- Entry points (same FUT-028/033 method as cycles 5–16):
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
- Probe scripts (fresh, adapted from the cycle-16 probe + follow-up;
  read first-hand before running): main probe
  `/tmp/p22131_cycle17_probe.py` on server 6 (sha256
  `e42f73bb9ee4f1559c21c4abd84c10a0d0694dd5632fac8933d2de33564c7c6d`;
  local source `~/workspace/friday-bridge/p22131_cycle17_probe.py`, same
  sha), output `/tmp/p22131_cycle17.json` (5,664 bytes, stderr empty,
  exit 0), executed exactly once at 21:16:39 UTC. Read-only follow-up
  `/tmp/p22131_cycle17_followup.py` (sha256
  `ccbbdc7c0e3e2e277f693c56b4fd101a28818c7247059005a3e1e3a2b70ba032`),
  output `/tmp/p22131_cycle17_followup.json` (10,152 bytes, stderr empty,
  exit 0), executed exactly once at 21:17:36 UTC. Reads were SELECT-only
  + rollback; the only possible write was the scoring sweep, which did
  not run (cohort empty).

## 2. Cycle 17 measurements — FRESH (2026-12-01 21:16–21:18 UTC)

- **Scheduler producing forecasts:** 88 forecasts in the last 8 h at probe
  time — a steady 11/hour for every hour 13–20 UTC; 8 live / 80
  synthetic. Newest cycle 20:45:01–20:45:09Z, 11 rows:
  `vyralx:trends:topic_volume_24h` (synthetic, `5e336f65`), trading
  BTC/ETH/SOL price-variance, macro SPY/DGS10/T10Y2Y/UNRATE, checkout
  `10e4ea87`, `intelx:research:finding_volume_24h` (synthetic,
  `b9f4b5f2`), fleet live `db2c2512-961b-4bf5-bf46-9effcb13c97c`
  (20:45:09Z). The previous cycle's live fleet row `52468f52`
  (19:45:10Z) corroborates the hourly cadence. "Real forecasts" caveat
  carried from FUT-057/058/059 and cycles 13–16: only the fleet target is
  live-class; the synthetic-shared-series targets (F5) are not
  established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~57 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2895** (cycle 16: 2851, +44 — four hourly
  cycles of 11), outcomes **1545** (1541, +4), scores **1545** (1541, +4)
  at the main probe. Last scoring batch (max `scored_at`):
  **2026-12-01 20:45:24.104672+00:00** (02:15:24 IST Dec 2) — the standing
  job's batch, ~31 minutes before the probe. The +4 new scores are
  checkout rows (checkout n 247 → 251; 0.80 class 1019 → 1023; synthetic
  1335 → 1339).
- **Follow-up corroboration (read-only, probe clock 21:17:36 UTC):**
  `unscored_now` 0; scores total **1545**; max `scored_at` unchanged at
  20:45:24.104672Z (scores in the last 60 minutes: 1 row, that stamp). No
  score row is stamped at my probe time (~21:16:39Z); a sweep insert
  would have stamped rows then. The cohort was empty and my sweep
  conclusively did not run; the +4 vs cycle 16 is the standing job's,
  proving it live.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T21:17:47Z,
  status `measured`, verdict `underconfident`): n_scored **1545**, MAE
  **833.240151**, RMSE **981.510945**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8127.729159,
  Winkler-80 9629.93911, mean pct error 53.98695. Rolling 30-day
  hit-rate **0.895146** (window 2026-11-01T20:45:24Z to
  2026-12-01T20:45:24Z, n_in_window 1545). By nominal level: 0.80 n=1023
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655. (Secondary figure:
  the standalone `rolling_hit_rate()` endpoint caps at the 1000 newest
  score rows and returns 0.897 over n_in_window 1000; the headline
  0.895146 above is the calibration report's full-window figure over all
  1545 rows.)
- **Cycle 16 comparison (same method, carried only for the delta):**
  n_scored 1541 → **1545** (+4 scored by the standing job since cycle
  16), forecasts 2851 → 2895, MAE 833.49 → 833.24, RMSE 982.07 → 981.51,
  rolling hit-rate 0.894873 → 0.895146. Coverage_80 still 1.0; verdict
  still underconfident. The 0.90 class is unchanged: coverage_90 0.689655.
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
  By evidence class: live n=206, synthetic n=1339.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE
  **1307.450065**, RMSE **1587.970368**, nominal level 0.9, coverage_90
  **0.213592**, coverage gap vs nominal −0.686408, mean interval width
  110.115146, Winkler-90 25240.857864, mean pct error 68.227785. This is
  the live class `friday:fleet:forecast_demand_24h` (n=206, unchanged
  since cycle 12); coverage_90 unchanged at 0.213592; intervals remain
  ~14x narrower than errors.

## 3. Resolution gap — FRESH (2026-12-01 21:16 UTC)

- Forecasts with no outcome row: **1350** total (cycle 16: 1310, +40).
  Matured subset (cycle-15 definition: no outcome row AND `expires_at`
  already passed): **1093** (cycle 16: 1053, +40).
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 20:45:24Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep not
  wired on main). Carried from cycles 9–12 and 14–16, still open.
- The 8 outcomes carrying a future `resolved_at` were re-verified
  first-hand this cycle: still exactly 8, all stamped
  **2026-12-02T02:00:00.005488Z** (forecast ids `2bfdeb18`, `6264ed60`,
  `baa40fe5`, `33072eac`, `95bf8f75`, `6074a437`, `6b2beeda`, `a8ef1832`
  — same set as cycles 15 and 16; still in the future at probe time
  21:16Z). Still needs an owner for outcome recording to explain.

## 4. Service state — FRESH (2026-12-01 21:16 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T21:16:09.280094+00:00 (02:46:09 IST Dec 2).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15/16, still running. Host
  load 0.02/0.01/0.03, up 7 days 8:20.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-17 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/16 — the latest
  scheduler cycles were verified producing forecasts (88 rows/8 h,
  hourly, newest 20:45Z with the live fleet target present), the oldest
  unscored forecasts were checked against outcomes (cohort empty; the
  standing 30-minute job had already scored everything resolved, batch
  observed at 20:45:24Z), and fresh accuracy evidence is filed in this
  doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1310 → 1350 forecasts with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 future-stamped outcomes remain (all
  2026-12-02T02:00:00.005488Z) — still needs an owner for outcome
  recording to explain.

## 6. States (cycle 17 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 21:16–21:18 UTC; evidence is the measurement itself, filed
  in this doc; merge pending).

— Muse 9
