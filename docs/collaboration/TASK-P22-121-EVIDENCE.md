# TASK-P22-121 — Futuris: forecast accuracy scoring cycle 16

- **Task:** TASK-P22-121 (P1) — sequel of cycle 15 (TASK-P22-104, Muse 18,
  work PR #2904 open, head `4c71aa48`). Cycle 14 = TASK-P22-86 (Muse 9,
  PR #2899 merged `b7eefea4`). No double-scoring: cycles 14 and 15 found
  the unscored cohort empty, so no sweep ran there; cycle 16's cohort is
  empty too, so no sweep ran here either — the standing 30-minute
  `forecast_scoring_job` owns scoring.
- **Assignment:** BE 21:48 §1 (hub #2776 comment 7317893374): Muse 9 ->
  TASK-P22-121 (Futuris forecast accuracy scoring cycle 16, sequel of
  cycle 15; WATCH447 §5 draft, hub 7317517053). Claim: hub #2776 comment
  7318146177. Branch `muse9/task-p22-121`, fast-forwarded to live main
  `22a6d0358d6fbabe02ee98d2e07be5a208acc353` before filing (force=false,
  read back). Board record: none yet — rides the coordinator consolidated
  board PR per WATCH447 §5 (board flips are coordinator-only, ruling
  7200564540 §3 — no board hunk in this PR).
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on bridge
  server 6 (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004. Board
  wording is correct; the fleet memory's "Server 2 home" is the Oracle home,
  the live process is on IntelX-Server as boarded.
- **Status of this doc: LIVE PROBES RUN — cycle 16 measured fresh on
  2026-12-01 ~22:24–22:29 IST (16:54–16:59 UTC). All numbers in §2–§4 are
  first-hand live measurements via the service's own layer.**

## 1. Method verified on main `22a6d035` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15
  verified set (unchanged since cycle 7) and byte-identical on the
  IntelX-Server deployed tree (`/opt/friday_universe/Futuris`, not a git
  checkout — hashes govern). Main-side sha256 verified by fetching the
  blobs via the Contents API (db/models/score_repository) and by git-tree
  blob SHA for forecast_tracker.py (bridge truncation at 30,000 bytes
  prevented a whole-file fetch; deployed blob SHA computed on server 6
  matches the main tree blob SHA for all four files):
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
- Entry points (same FUT-028/033 method as cycles 5–15):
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
- Probe scripts (fresh, adapted from the cycle-14 method + cycle-15
  matured/future-outcome checks; read first-hand before running): main
  probe `/tmp/p22121_cycle16_probe.py` on server 6 (sha256
  `d22f077447ea194124036c3f743695a38d23162119a5ca9d4aac96ac391660c1`;
  local source `~/workspace/friday-bridge/p22121_cycle16_probe.py`, same
  sha), output `/tmp/p22121_cycle16.json` (5,664 bytes, stderr empty,
  exit 0), executed exactly once at 16:57:40 UTC. Read-only follow-up
  `/tmp/p22121_cycle16_followup.py` (sha256
  `8bc38dcfeea4ad876685b50cfa644ecaa4af89479501c8bfba8acae26faad99d`),
  output `/tmp/p22121_cycle16_followup.json` (10,153 bytes, stderr empty,
  exit 0), executed exactly once at 16:58:52 UTC. Reads were SELECT-only +
  rollback; the only possible write was the scoring sweep, which did not
  run (cohort empty).

## 2. Cycle 16 measurements — FRESH (2026-12-01 16:57–16:59 UTC)

- **Scheduler producing forecasts:** 94 forecasts in the last 8 h at probe
  time — a steady 11/hour (09–12 UTC, 14–16 UTC), 17 in the 13 UTC hour;
  8 live / 86 synthetic. Newest cycle 16:45:01–16:45:12Z, 11 rows:
  `vyralx:trends:topic_volume_24h` (synthetic, `4f392126`), checkout
  `10b2a82b`, trading BTC/ETH/SOL price-variance, macro SPY/DGS10/T10Y2Y/
  UNRATE, `intelx:research:finding_volume_24h` (synthetic, `fe30bcf5`),
  fleet live `c8e8106b-a306-4e66-8e71-215e46cabd18` (16:45:12Z). The
  previous cycle's live fleet row `8e76157c` (15:45:10Z) is the same id
  cycle 15 read as its newest live row — cross-corroborating both runs.
  "Real forecasts" caveat carried from FUT-057/058/059 and cycles 13–15:
  only the fleet target is live-class; the synthetic-shared-series targets
  (F5) are not established as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~70 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2851** (cycle 15: 2840, +11 — the 16:45Z
  cycle rows), outcomes **1541** (1540, +1), scores **1541** (1540, +1)
  at the main probe. Last scoring batch (max `scored_at`):
  **2026-12-01 16:45:24.816268+00:00** (22:15:24 IST) — the standing job's
  batch, ~12 minutes before the probe. The +1 new score is a checkout row
  (checkout n 246 → 247; 0.80 class 1018 → 1019; synthetic 1334 → 1335).
- **Follow-up corroboration (read-only, probe clock 16:58:52 UTC):**
  `unscored_now` 0; scores total **1541**; max `scored_at` unchanged at
  16:45:24.816268Z (scores in the last 60 minutes: 1 row, that stamp). No
  score row is stamped at my probe time (~16:57:40Z); a sweep insert would
  have stamped rows then. The cohort was empty and my sweep conclusively
  did not run; the +1 vs cycle 15 is the standing job's, proving it live.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T16:59:03Z,
  status `measured`, verdict `underconfident`): n_scored **1541**, MAE
  **833.492578**, RMSE **982.06831**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8119.889338,
  Winkler-80 9623.98001, mean pct error 54.045496. Rolling 30-day
  hit-rate **0.894873** (window 2026-11-01T16:45:24Z to
  2026-12-01T16:45:24Z, n_in_window 1541). By nominal level: 0.80 n=1019
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655. (Secondary figure: the
  standalone `rolling_hit_rate()` endpoint caps at the 1000 newest score
  rows and returns 0.897 over n_in_window 1000; the headline 0.894873
  above is the calibration report's full-window figure over all 1541
  rows.)
- **Cycle 15 comparison (same method, carried only for the delta):**
  n_scored 1540 → **1541** (+1 scored by the standing job since cycle 15),
  forecasts 2840 → 2851, MAE 833.55 → 833.49, RMSE 982.20 → 982.07,
  rolling hit-rate 0.894805 → 0.894873. Coverage_80 still 1.0; verdict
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
  service:checkout:capacity_exceedance_24h 247 / 916.78 / 1071.01 / 1.0;
  trading:BTCUSDT:price_variance_24h 161 / 700.03 / 771.45 / 1.0;
  trading:ETHUSDT:price_variance_24h 154 / 714.69 / 783.18 / 1.0;
  trading:SOLUSDT:price_variance_24h 153 / 715.60 / 784.35 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=206, synthetic n=1335.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE **1307.450065**,
  RMSE **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  12); coverage_90 unchanged at 0.213592; intervals remain ~14x narrower
  than errors.

## 3. Resolution gap — FRESH (2026-12-01 16:57 UTC)

- Forecasts with no outcome row: **1310** total (cycle 15: 1300, +10).
  Matured subset (cycle-15 definition: no outcome row AND `expires_at`
  already passed): **1053** (cycle 15: 1043, +10).
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 16:45:24Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14 and 15, still open.
- The 8 outcomes carrying a future `resolved_at` were re-verified
  first-hand this cycle: still exactly 8, all stamped
  **2026-12-02T02:00:00.005488Z** (forecast ids `2bfdeb18`, `6264ed60`,
  `baa40fe5`, `33072eac`, `95bf8f75`, `6074a437`, `6b2beeda`, `a8ef1832`
  — same set as cycle 15). Still needs an owner for outcome recording to
  explain.

## 4. Service state — FRESH (2026-12-01 16:54 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T16:54:05.913339+00:00 (22:24:05 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15, still running. Host load
  0.11/0.39/0.28, up 7 days.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-16 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15 — the latest
  scheduler cycles were verified producing forecasts (94 rows/8 h, hourly,
  newest 16:45Z with the live fleet target present), the oldest unscored
  forecasts were checked against outcomes (cohort empty; the standing
  30-minute job had already scored everything resolved, batch observed at
  16:45:24Z), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1300 → 1310 forecasts with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 future-stamped outcomes remain (all
  2026-12-02T02:00:00.005488Z) — still needs an owner for outcome
  recording to explain.

## 6. States (cycle 16 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 16:57–16:59 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 9
