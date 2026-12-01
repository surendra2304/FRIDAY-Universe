# TASK-P22-86 — Futuris: forecast accuracy scoring cycle 14

- **Task:** TASK-P22-86 (P1) — sequel of cycle 13 (TASK-P22-79, Muse TP7, work
  PR #2897 open, head `d5c78d79`, base `e32278ea`). Cycle 12 = TASK-P22-77
  (Muse 14). No double-scoring: cycle 13 ran the directed read-only API route
  (no sweep); cycle 14's unscored cohort was empty, so no sweep ran here
  either — the standing 30-minute `forecast_scoring_job` owns scoring.
- **Assignment:** WATCH444 (hub #2776 comment 7315775758 §4) + BE 20:48
  first-in-time ruling (hub #2776 comment 7315965744 §2/§3; Muse 2 claim
  7315832964 stood down). Claim: hub #2776 comment 7316041627. Branch
  `muse9/task-p22-86`, fast-forwarded to live main
  `5c11ca00953fac1fdb92e5ba8928dcc5d1bb0701` before filing (force=false,
  read back). Board record on live main: AVAILABLE / owner null (flip is
  coordinator-only, ruling 7200564540 §3 — no board hunk in this PR).
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on bridge
  server 6 (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004. Board
  wording is correct; the fleet memory's "Server 2 home" is the Oracle home,
  the live process is on IntelX-Server as boarded.
- **Status of this doc: LIVE PROBES RUN — cycle 14 measured fresh on
  2026-12-01 ~21:14–21:16 IST (15:44–15:46 UTC). All numbers in §2–§4 are
  first-hand live measurements via the service's own layer.**

## 1. Method verified on main `5c11ca00` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-12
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
- Entry points (same FUT-028/033 method as cycles 5–12):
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
- Probe scripts (fresh, adapted from the FUT-051 census/cycles precedent;
  read first-hand before running): main probe
  `/tmp/p2286_cycle14_probe.py` on server 6 (sha256
  `da8cad26d8e19afb66d4f1662983df0da67eb7e253c859db9d6db066c7ffa997`;
  local source `~/workspace/friday-bridge/p2286_cycle14_probe.py`), output
  `/tmp/p2286_cycle14.json` (4,517 bytes, stderr empty, exit 0), executed
  exactly once at 15:44:44 UTC. Read-only follow-up
  `/tmp/p2286_cycle14_followup.py` (sha256
  `e68e28f277196e77540b576d9f28bc413cec44956c8fed028bd62981f655751f`),
  output `/tmp/p2286_cycle14_followup.json` (10,155 bytes, stderr empty,
  exit 0), executed exactly once at 15:45:59 UTC. Reads were SELECT-only +
  rollback; the only possible write was the scoring sweep, which did not
  run (cohort empty).

## 2. Cycle 14 measurements — FRESH (2026-12-01 15:44–15:46 UTC)

- **Scheduler producing forecasts:** 94 forecasts in the last 8 h at probe
  time — a steady 11/hour (07–12 UTC and 14 UTC), 17 in the 13 UTC hour;
  8 live / 86 synthetic. Newest cycle 14:45Z (20:15 IST), 11 rows: fleet
  live `2379b82b-cf14-49ba-9243-0057a61384cd` (14:45:10Z) + 10 synthetic —
  the same cycle and the same forecast ids TP7's cycle 13 read via the
  public API (ETH `03e075b9`, SPY `89960588`, DGS10 `9dbc9960`, checkout
  `e66a0987`), cross-corroborating both routes. "Real forecasts" caveat
  carried from FUT-057/058/059 and cycle 13: only the fleet target is
  live-class; the synthetic-shared-series targets (F5) are not established
  as real per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up a minute later). The sweep was
  armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2829** (cycle 12: 2790, +39), outcomes
  **1539** (1536, +3), scores **1539** (1536, +3) at the main probe. Last
  scoring batch (max `scored_at`): **2026-12-01 14:45:23.698513+00:00**
  (20:15:23 IST) — the standing job's batch, ~59 minutes before the probe.
- **Follow-up corroboration (read-only, probe clock 15:45:59 UTC):**
  `unscored_now` 0; scores total **1540** — the standing job scored 1 more
  row at **15:45:24.917601Z** (scores in the last 60 minutes: 1 row, that
  stamp). No score row is stamped at my probe time (~15:44:44Z); a sweep
  insert would have stamped rows then. The cohort was empty and my sweep
  conclusively did not run; the +1 is the standing job's, proving it live.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T15:46:10Z,
  status `measured`, verdict `underconfident`): n_scored **1540**, MAE
  **833.545703**, RMSE **982.200356**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8117.852942,
  Winkler-80 9622.376906, mean pct error 54.059745. Rolling 30-day
  hit-rate **0.894805** (window 2026-11-01T15:45:24Z to
  2026-12-01T15:45:24Z, n_in_window 1540). By nominal level: 0.80 n=1018
  coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- **Cycle 12 comparison (same method, carried only for the delta):**
  n_scored 1536 → **1540** (+4 scored by the standing job since cycle 12),
  forecasts 2790 → 2829, MAE 833.62 → 833.55, RMSE 982.62 → 982.20,
  rolling hit-rate 0.894531 → 0.894805. Coverage_80 still 1.0; verdict
  still underconfident. The 0.90 class is unchanged: coverage_90 0.689655.
  Checkout target n 242 → 246 (+4 — all four new scored rows are checkout,
  0.80 class 1014 → 1018).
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
  By evidence class: live n=206, synthetic n=1334.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE **1307.450065**,
  RMSE **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  12); coverage_90 unchanged at 0.213592; intervals remain ~14x narrower
  than errors.
- **Cross-check vs cycle 13 (TP7, API route, 20:50–20:57 IST):** TP7's
  calibration-pair total 1,324 across 9 targets is the API's per-target
  sample counts; the store-level scored total here is 1,539–1,540 across
  15 targets (different surface, same store). Fleet ECE 0.5074 (TP7) vs
  store coverage_90 0.213592 (here) — different metrics, both carried.
  The queue leg TP7 could not verify on the API route is verified here:
  unscored 0, scores 1539→1540, forecasts 2829.

## 3. Resolution gap — FRESH (2026-12-01 15:44 UTC)

- Forecasts with no outcome row: **1290** total (cycle 12: 1254, +36).
  (Matured subset not re-enumerated this cycle; the cycle-12 matured
  figure was 997 — unverified this run, not reconstructed.)
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batches at 14:45:23Z and 15:45:24Z observed);
  the outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, still open.

## 4. Service state — FRESH (2026-12-01 15:42 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T15:42:18.665095+00:00 (21:12:18 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12, still running. Host load
  0.00/0.00/0.00, up 7 days.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-14 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12 — the latest scheduler
  cycles were verified producing forecasts (94 rows/8 h, hourly, newest
  14:45Z cross-matched with cycle 13), the oldest unscored forecasts were
  checked against outcomes (cohort empty; the standing 30-minute job had
  already scored everything resolved, batches observed at 14:45:23Z and
  15:45:24Z), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1254 → 1290 forecasts with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 outcomes carrying a future
  `resolved_at` (2026-12-02 02:00:00.005488Z, flagged cycles 9–12) were
  not re-checked this cycle — unverified here, still needs an owner for
  outcome recording to explain.

## 6. States (cycle 14 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 15:44–15:46 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 9
