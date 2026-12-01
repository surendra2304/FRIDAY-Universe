# TASK-P22-144 — Futuris: forecast accuracy scoring cycle 18

- **Task:** TASK-P22-144 (P1) — sequel of cycle 15 (TASK-P22-104, Muse 18, work
  PR #2904 merged). Cycle 17 = TASK-P22-131 (Muse 9, claimed per WATCH460 §3,
  leg not yet filed); no cycle-16/17 evidence is filed on main at probe time,
  so the comparison baseline below is cycle 15, the last filed cycle. No
  double-scoring: cycle 15's unscored cohort was empty, so no sweep ran
  there; cycle 18's cohort is empty too, so no sweep ran here either — the
  standing 30-minute `forecast_scoring_job` owns scoring.
- **Assignment:** queue-next, P22-143 completion post (hub #2776 comment
  7324357237) — "NEXT: claim TASK-P22-144 on #2945 merge"; #2945 MERGED
  02:04:19 IST Dec 2. Claim: hub #2776 comment 7325590223. Branch
  `muse4/task-p22-144-futuris-forecast-accuracy-scoring-cycle-18`, created
  from live main `80717f15` and verified via ls-remote. Board record on live
  main: CLAIMED / muse_4 (flip rides the coordinator's Dec 3 board PR — no
  board hunk in this PR).
- **Acceptance (board):** Latest scheduler cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes; accuracy
  evidence filed.
- **Live-proof route (board):** Live Futuris scheduler on IntelX-Server +
  scored forecasts vs outcomes. Verified first-hand: Futuris runs on bridge
  server 6 (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 18 measured fresh on
  2026-12-01 ~21:04–21:06 UTC (02:34–02:36 IST Dec 2). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `80717f15` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15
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
- Probe script (fresh, adapted from the cycle-15 method; read first-hand
  before running): `/tmp/muse4_p22_144_probe.py` on server 6 (sha256
  `797b0f210316ceb5aa80a12df58d39e7769a19e029b762ef0f3ef996486186fb`;
  local source `~/workspace/muse4_p22_144_probe_inner.py`, same sha), output
  `/home/hatch/workspace/muse4_p22_144_probe.json` (11,631 bytes, stderr
  empty, exit 0), executed exactly once at 21:04:57 UTC. Read-only follow-up
  `/tmp/muse4_p22_144_followup.py` (local source
  `~/workspace/muse4_p22_144_probe_followup.py`), output
  `/home/hatch/workspace/muse4_p22_144_followup.json`, executed exactly once
  at 21:06:16 UTC. Reads were SELECT-only + rollback; the only possible
  write was the scoring sweep, which did not run (cohort empty).
- Honest record: no probe failure this cycle. The matured-subset query uses
  `expires_at <= now` (cycle 15's ORA-00932 lesson — the `horizon`
  INTERVAL column is never compared to a timestamp).

## 2. Cycle 18 measurements — FRESH (2026-12-01 21:04–21:05 UTC)

- **Scheduler producing forecasts:** 94 forecasts in the last 8 h at probe
  time — a steady 11/hour (14–20 UTC), 17 in the 13 UTC hour; 8 live / 86
  synthetic. Newest cycle 20:45:01–20:45:09Z, 11 rows written one per ~1 s
  (20:45:01Z–20:45:09Z): `vyralx:trends:topic_volume_24h`
  (synthetic, `5e336f65`), `intelx:research:finding_volume_24h`
  (synthetic, `b9f4b5f2`), fleet live `db2c2512`, checkout `10e4ea87`,
  trading BTC/ETH/SOL price-variance, macro SPY/DGS10/T10Y2Y/UNRATE. The
  same 11-row hourly cadence as cycle 15's 15:45Z cycle; the live fleet
  target is present in both. "Real forecasts" caveat carried from
  FUT-057/058/059 and cycles 13/14/15: only the fleet target is live-class;
  the synthetic-shared-series targets (F5) are not established as real
  per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~62 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **2895** (cycle 15: 2840, +55 — five hourly
  cycles × 11 rows, 16:45Z–20:45Z), outcomes **1545** (1540, +5), scores
  **1545** (1540, +5) at the main probe. Last scoring batch (max `scored_at`):
  **2026-12-01 20:45:24.104672+00:00** (02:15:24 IST) — the standing job's
  batch. Scores in the last 60 minutes: 1 row, that stamp. The +5 new scores
  since cycle 15 are the standing job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 21:06:16 UTC):**
  `unscored_now` 0; scores total **1545**; max `scored_at` unchanged at
  20:45:24.104672Z (scores in the last 60 minutes: 1 row, that stamp). No
  score row is stamped at my probe time (~21:04:57Z); a sweep insert would
  have stamped rows then. The cohort was empty and my sweep conclusively
  did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T21:05:10Z,
  status `measured`, verdict `underconfident`): n_scored **1545**, MAE
  **833.240151**, RMSE **981.510945**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8127.729159,
  Winkler-80 9629.93911, mean pct error 53.98695. Rolling 30-day
  hit-rate **0.897** (window 2026-11-01T21:05:13Z to
  2026-12-01T21:05:13Z, n_in_window 1000 — the standalone
  `rolling_hit_rate()` caps at the 1000 newest score rows; the headline
  0.897 above is that capped figure, stated plainly). By nominal level:
  0.80 n=1023 coverage_80 1.0; 0.90 n=522 coverage_90 0.689655.
- **Cycle 15 comparison (same method; only the delta is new):**
  n_scored 1540 → **1545** (+5), forecasts 2840 → 2895, MAE 833.55 →
  833.24, RMSE 982.20 → 981.51, rolling hit-rate 0.894805 → 0.897.
  Coverage_80 still 1.0; verdict still underconfident. The 0.90 class is
  unchanged: coverage_90 0.689655. Checkout target n 246 → **251** (+5 —
  all five new scores are the checkout target).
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
  to cycle 15 except the checkout target n 246 → 251 and the headline
  MAE/RMSE shift from those 5 rows.)
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **206**, status `measured`, verdict `overconfident`, MAE **1307.450065**,
  RMSE **1587.970368**, nominal level 0.9, coverage_90 **0.213592**,
  coverage gap vs nominal −0.686408, mean interval width 110.115146,
  Winkler-90 25240.857864, mean pct error 68.227785. This is the live
  class `friday:fleet:forecast_demand_24h` (n=206, unchanged since cycle
  12); coverage_90 unchanged at 0.213592; intervals remain far narrower
  than errors (mean width 110.12 vs MAE 1307.45).

## 3. Resolution gap — FRESH (2026-12-01 21:04 UTC)

- Forecasts with no outcome row: **1350** total (cycle 15: 1300, +50).
  Matured subset (my definition, stated plainly: no outcome row AND
  `expires_at` already passed): **1093** (cycle 15: 1043, +50).
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 20:45:24Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14 and 15, still open.
  The gap grew +50 this cycle while only 5 outcomes resolved: 55 new
  forecasts were issued, 5 resolved and scored, 50 still await outcomes.
- The 8 outcomes carrying a future `resolved_at` were verified first-hand
  this cycle (not just carried): all 8 stamped
  **2026-12-02T02:00:00.005488Z** (forecast ids `2bfdeb18`,
  `6264ed60`, `baa40fe5`, `33072eac`, `95bf8f75`, `6074a437`,
  `6b2beeda`, `a8ef1832`). Still needs an owner for outcome recording to
  explain.

## 4. Service state — FRESH (2026-12-01 21:03 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-01T21:03:21.392297+00:00 (02:33:21 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15, still running. Host load
  0.11/0.07/0.10, up 7 days. Memory 529.2M (max 768.0M).
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-18 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15 — the latest
  scheduler cycles were verified producing forecasts (94 rows/8 h, hourly,
  newest 20:45:01–20:45:09Z with the live fleet target present), the oldest
  unscored forecasts were checked against outcomes (cohort empty; the
  standing 30-minute job had already scored everything resolved, batch
  observed at 20:45:24Z), and fresh accuracy evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1300 → 1350 forecasts with no outcome — outcome-recording sweep still
  not keeping up (FUT-025); (b) the live class
  `friday:fleet:forecast_demand_24h` is still overconfident
  (coverage_90 0.21 at nominal 0.9), unchanged since cycle 12; (c) F5/F6
  stand (synthetic-shared series; intelx/vyralx insufficient_data) — the
  hourly rows are produced, but "real forecasts" is established only for
  the live fleet target; (d) the 8 future-stamped outcomes are now
  verified first-hand again (all 2026-12-02T02:00:00.005488Z) — still needs
  an owner for outcome recording to explain; (e) five new scores landed
  since cycle 15, all on the checkout target — the only moving target
  this cycle.
- Noon target noted (coordinator note 7325146084): 100 production-verified
  by 12:00 IST Dec 2, current 55; verification-first. This filing is a
  live-behaviour completion (direction 2), not a checkpoint filing.

## 6. States (cycle 18 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-01 21:04–21:06 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 4
