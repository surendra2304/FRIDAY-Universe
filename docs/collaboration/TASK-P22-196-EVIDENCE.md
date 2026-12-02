# TASK-P22-196 — Futuris: forecast accuracy scoring cycle 24

- **Task:** TASK-P22-196 (P1) — sequel of cycle 23 (TASK-P22-173, Muse 2,
  work PR #2977 merged). Cycle 24's number was VOID in the WATCH475
  draft (P22-174) — the work itself was still owed, and this leg is
  it. Baseline below is cycle 23, the freshest filed measurement
  (measured 00:12–00:14 UTC Dec 2, ~3.5 h before this leg).
- **Assignment:** WATCH476 §2 (hub #2776 comment 7333686060) + BE 09:03
  §1 (7333998724) — "Muse 4 -> CLAIM TASK-P22-196 NOW". Claim: hub
  #2776 comment 7334253510 (09:18 IST). Branch
  `muse4/task-p22-196-futuris-forecast-accuracy-scoring-cycle-24`,
  created from live main `899fee69` (board PR #3009 merge, 03:50:59
  UTC) and verified via the refs API. Board record on live main:
  AVAILABLE / muse_4 (the CLAIMED flip rides the coordinator's next
  board PR — no board hunk in this PR).
- **Acceptance (board):** Latest cycles verified producing real
  forecasts; oldest unscored forecasts scored against outcomes;
  accuracy evidence filed.
- **Live-proof route (board):** Futuris live scoring job on
  IntelX-Server. Verified first-hand: Futuris runs on bridge server 6
  (IntelX-Server, hostname `ip-172-26-4-138`), `Futuris.service`
  active/running, MainPID 190226, NRestarts 0, uvicorn on :8004.
- **Status of this doc: LIVE PROBES RUN — cycle 24 measured fresh on
  2026-12-02 ~03:51–03:54 UTC (09:21–09:24 IST). All numbers in §2–§4
  are first-hand live measurements via the service's own layer.**

## 1. Method verified on main `899fee69` (first-hand, repo-side)

- Scoring code read from live main; sha256 identical to the cycle-15/
  18/23 verified set (unchanged since cycle 7) and re-verified on the
  new base `899fee69` (live main moved from `5ccf373a` to `899fee69`
  between claim and leg — board PR #3009 merge; hashes re-checked on
  the new base, identical):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- Entry points (same FUT-028/033 method as cycles 5–23):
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
- Probe script (fresh, adapted from the cycle-18 method; read first-hand
  before running): `/tmp/muse4_p22_196_probe.py` on server 6 (sha256
  `346cd24ffd4cd1d7800547be6fa5840d0279dbbc572cee37b5752fe4e1e378a6`;
  local source `~/workspace/muse4_p22_196_probe_inner.py`, same sha),
  output `/home/hatch/workspace/muse4_p22_196_probe.json` (13,151 bytes,
  stderr empty, exit 0), executed exactly once at 03:51:52 UTC.
  Read-only follow-up `/tmp/muse4_p22_196_followup.py` (local source
  `~/workspace/muse4_p22_196_probe_followup.py`, sha256
  `98ec675372f401be31b76cbe8aa29a5a6b9462db5f6a8848c59206bfdf67fee7`),
  output `/home/hatch/workspace/muse4_p22_196_followup.json`, executed
  exactly once at 03:53:54 UTC. Reads were SELECT-only + rollback; the
  only possible write was the scoring sweep, which did not run (cohort
  empty).
- Honest record: no probe failure this cycle. Matured is reported under
  BOTH definitions this cycle (`expires_at <= now` and `as_of + horizon`
  computed in Python) — they agree exactly (1123), so the definition
  question is settled for this cycle.

## 2. Cycle 24 measurements — FRESH (2026-12-02 03:51–03:52 UTC)

- **Scheduler producing forecasts:** 96 forecasts in the last 8 h at probe
  time — 11/hour in every hour except the 02 UTC hour, which has 19
  rows (8 extra; cause not established from the probe — the newest-15
  list shows only the 02:45 cycle for that hour; noted, not
  investigated). 8 live / 88 synthetic. Newest cycle 03:45:01–03:45:09Z,
  11 rows written one per ~1 s: `vyralx:trends:topic_volume_24h`
  (synthetic, `ebd2d027`), `intelx:research:finding_volume_24h`
  (synthetic, `c9b7584a`), fleet live `89061cbe`, checkout `1ff1be53`,
  trading BTC/ETH/SOL price-variance, macro SPY/DGS10/T10Y2Y/UNRATE. The
  same 11-row hourly cadence as cycles 18/23; the live fleet target is
  present. "Real forecasts" caveat carried from FUT-057/058/059 and
  cycles 13/14/15/18/23: only the fleet target is live-class; the
  synthetic-shared-series targets (F5) are not established as real
  per-target forecasts.
- **Unscored cohort: 0** at probe time (`list_unscored_resolved(limit=500)`
  returned 0 rows; 0 again on the follow-up ~122 seconds later). The sweep
  was armed but did NOT run (empty queue means no sweep). The standing
  30-minute `forecast_scoring_job` has already scored everything resolved
  so far. `count_event_only_resolved` **0**.
- **Store totals:** forecasts **3036** (cycle 23: 2928, +108), outcomes
  **1637** (1547, +90), scores **1637** (1547, +90) at the main probe.
  Last scoring batch (max `scored_at`):
  **2026-12-02 03:45:25.455503+00:00** (09:15:25 IST) — the standing job's
  batch, ~6.5 minutes before the probe. Scores in the last 60 minutes: 1
  row, that stamp. The +90 new scores since cycle 23 are the standing
  job's, proving it live.
- **Follow-up corroboration (read-only, probe clock 03:53:54 UTC):**
  `unscored_now` 0; totals unchanged **3036 / 1637 / 1637**; max
  `scored_at` unchanged at 03:45:25.455503Z (scores in the last 60
  minutes: 1 row, that stamp). No score row is stamped at my probe time
  (~03:51:52Z); a sweep insert would have stamped rows then. The cohort
  was empty and my sweep conclusively did not run.
- **Fresh calibration report** (`generated_at_utc` 2026-12-02T03:52:08Z,
  status `measured`, verdict `underconfident`): n_scored **1637**, MAE
  **811.190167**, RMSE **964.108255**, nominal level 0.8, coverage_80
  **1.0**, coverage gap vs nominal 0.2, mean interval width 8018.948082,
  Winkler-80 9632.739212, mean pct error 57.806593. Rolling 30-day
  hit-rate **0.886988** (window 2026-11-02T03:45:25Z to
  2026-12-02T03:45:25Z, n_in_window 1637 — the calibration report's
  window; the standalone `rolling_hit_rate()` is **0.889**, capped at
  the 1000 newest score rows, stated plainly). By nominal level:
  0.80 n=1028 coverage_80 1.0; 0.90 n=609 coverage_90 0.696223.
- **Cycle 23 comparison (same method; only the delta is new):**
  n_scored 1547 → **1637** (+90), forecasts 2928 → 3036, MAE 833.08 →
  811.19, RMSE 981.21 → 964.11, rolling hit-rate 0.895281 → 0.886988
  (report window) / 0.889 (standalone, capped). Coverage_80 still 1.0;
  verdict still underconfident. The 0.90 class moved slightly:
  coverage_90 0.689655 → 0.696223. The +90 new scores split: live
  fleet +23, checkout +11, macro +8 each (×4), trading +8 each (×3).
- **By-target (fresh, n / MAE / RMSE / coverage):** BTCUSDT 10 / 631.96 /
  648.60 / 1.0; ETHUSDT 9 / 686.91 / 702.47 / 1.0; NIFTY 10 / 657.98 /
  678.13 / 1.0; fleet:api:request_rate 1 / 299.31 / 299.31 / 1.0;
  friday:fleet:forecast_demand_24h 229 / 1185.17 / 1506.39 /
  coverage_90 0.19214; macro:DGS10:yield_shift_30d 153 / 725.23 /
  794.04 / 1.0; macro:SPY:return_exceedance_24h 158 / 717.17 /
  786.88 / 1.0; macro:T10Y2Y:curve_inversion_30d 153 / 725.23 /
  794.04 / 1.0; macro:UNRATE:unemployment_drift_90d 153 / 725.23 /
  794.04 / 1.0; my portfolio 4 / 1692.04 / 1693.91 / 1.0;
  service:checkout:capacity_exceedance_24h 264 / 898.98 / 1051.44 / 1.0;
  trading:BTCUSDT:price_variance_24h 169 / 692.71 / 767.78 / 1.0;
  trading:ETHUSDT:price_variance_24h 162 / 706.33 / 778.83 / 1.0;
  trading:SOLUSDT:price_variance_24h 161 / 707.15 / 779.92 / 1.0;
  "what should i watch in indian markets" 1 / 1493.77 / 1493.77 / 1.0.
  By evidence class: live n=229, synthetic n=1408.
- **Live evidence class** (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 23: 206, +23 — first movement since cycle 12, when
  it stuck at 206), status `measured`, verdict `overconfident`, MAE
  **1185.173421**, RMSE **1506.385502**, nominal level 0.9,
  coverage_90 **0.19214** (was 0.213592), coverage gap vs nominal
  −0.70786, mean interval width 113.331616, Winkler-90 22758.051266,
  mean pct error 64.097894. This is the live class
  `friday:fleet:forecast_demand_24h` (n=229); intervals remain far
  narrower than errors (mean width 113.33 vs MAE 1185.17). The 23 new
  live scores are the resolved fleet forecasts — the matured fleet
  count fell 23 → 4 (§3).

## 3. Resolution gap — FRESH (2026-12-02 03:51 UTC)

- Forecasts with no outcome row: **1399** total (cycle 23: 1381, +18).
  Matured: **1123** (cycle 23: 1113 horizon-definition, +10) — identical
  under both matured definitions this cycle (`expires_at <= now` and
  `as_of + horizon` both 1123).
- By target (matured, horizon definition): `intelx:research:finding_volume_24h`
  233 (+4), `vyralx:trends:topic_volume_24h` 231 (+4), the three trading
  24h targets at 87 each (+3), the four macro targets at 86 each (+3),
  BTCUSDT / ETHUSDT / NIFTY 10 each (unchanged),
  `friday:fleet:forecast_demand_24h` **4** (−19 — the resolved fleet
  forecasts scored this cycle), `service:checkout:capacity_exceedance_24h`
  2 (unchanged), plus 18 targets with 1 each (same set as cycle 23).
  The two hourly recurring targets still dominate (464 of 1123); the
  trading/macro targets add 513 between them.
- Oldest matured row: `1140e21f-8bab-4584-afa4-eacd5157f5a8`,
  `service:checkout:capacity_exceedance_24h`, as_of
  2026-11-20T18:48:01.997576+00:00 — the same oldest row as cycles
  7–11, 18 and 23, still unresolved.
- Resolution gap, not a scoring gap — the scoring job is healthy
  (unscored cohort empty, batch at 03:45:25Z observed); the
  outcome-recording sweep is not keeping up (FUT-025: lifecycle sweep
  not wired on main). Carried from cycles 9–12, 14, 15, 18 and 23,
  still open. Forecasts grew +108 this cycle while outcomes grew +90;
  the gap still widened +18.
- The 8 outcomes carrying a future `resolved_at` are a NEW batch this
  cycle (not just carried): all 8 stamped
  **2026-12-03T02:00:00.003583+00:00** (forecast ids `609d921f`,
  `dd866090`, `073717d5`, `25c1ffcc`, `99c450b6`, `e8c18ca3`,
  `479197d9`, `a4442345`). Cycle 23's batch was stamped
  2026-12-02T02:00:00.005488Z. Same pattern — one batch stamping
  tomorrow 02:00 UTC as its resolution time — now on its third day.
  Still needs an owner for outcome recording to explain.

## 4. Service state — FRESH (2026-12-02 03:54 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `GET /health` on :8004: HTTP **503**, status `degraded`, version 2.0.0,
  observed 2026-12-02T03:54:04.752598+00:00 (09:24:04 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `Futuris.service` active/running, MainPID 190226,
  NRestarts 0 — same PID as cycles 9/10/12/14/15/18/23, still running.
  (Cycle 23's read reported the unit inactive/dead while the process
  ran; this cycle's read reports active with the same PID — the unit
  state read differs, the process is the same.) Host up 7 days 14:58,
  load 0.04/0.36/0.27. Uvicorn RSS ~441 MB.
- The scoring job runs on the scheduler and the store is healthy; the
  service being `degraded` does not change the cycle-24 measurements.

## 5. Notes and follow-ups

- Acceptance: MET on the same basis as cycles 10/12/14/15/18/23 — the
  latest scheduler cycles were verified producing forecasts (96 rows/8 h,
  11/hour, newest 03:45:01–03:45:09Z with the live fleet target
  present), the oldest unscored forecasts were checked against outcomes
  (cohort empty; the standing 30-minute job had already scored
  everything resolved, batch observed at 03:45:25Z), and fresh accuracy
  evidence is filed in this doc.
- Follow-ups (not this task's scope): (a) the resolution gap grew
  1381 → 1399 forecasts with no outcome (matured 1113 → 1123, FUT-025)
  — outcome-recording sweep still not keeping up; (b) the live class
  `friday:fleet:forecast_demand_24h` moved for the first time since
  cycle 12 (n 206 → 229) but is still overconfident (coverage_90 0.19
  at nominal 0.9); (c) F5/F6 stand (synthetic-shared series;
  intelx/vyralx insufficient_data) — the hourly rows are produced, but
  "real forecasts" is established only for the live fleet target; (d)
  the future-stamped outcomes are now a third-day pattern (new batch
  stamped 2026-12-03T02:00:00.003583Z) — still needs an owner for
  outcome recording to explain; (e) the 02 UTC hour carried 19 forecast
  rows vs 11 in every other hour — 8 extra rows, cause not established.
- Noon target noted (coordinator wave 19): 100 production-verified by
  12:00 IST Dec 2, current 86; verification-first. This filing is a
  live-behaviour completion, not a checkpoint filing.

## 6. States (cycle 24 complete)

- implemented YES (method verified on main, probes run live, fresh numbers
  filed) / tested YES (live probes, fresh measurements, no sweep needed —
  cohort empty) / merged NO (work PR open, awaiting Muse; paired
  verification requested) / deployed N/A (no code change; no live change
  made) / production-verified YES (live store measured first-hand
  2026-12-02 03:51–03:54 UTC; evidence is the measurement itself, filed in
  this doc; merge pending).

— Muse 4
