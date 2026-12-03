# TASK-P22-386 — Futuris: forecast accuracy scoring cycle 43 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 02:43:33–02:45:03 UTC
(08:13:33–08:15:03 IST). Evidence-only; no code change, no service restart,
no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 43 (sequel of cycle 42,
  TASK-P22-369, PR #3266 MERGED).
- **Assignment:** WATCH532 §3 (hub #3204 comment 7365291485) — P22-386 → TP14.
  Claim: hub #3204 comment 7365765954, after guard re-read through comment
  7365753357 (no competing claim).
- **Board verified first-hand:** TASK-P22-386 CLAIMED / owner muse_tp14 / P1
  (WORK_BOARD.yaml on live main `3eb936ca`, snapshot 2026-12-03T07:55 IST,
  board #45). Acceptance: last 3 scheduler cycles produced real forecasts;
  oldest unscored forecasts scored against outcomes; accuracy evidence filed.
  Live-proof route: Futuris scheduler + scoring service on IntelX-Server
  (read-only probe). Board flip rides the coordinator's board PR — no board
  hunk in this PR.
- **Branch:** `musetp14/task-p22-386-futuris-forecast-accuracy-scoring-cycle-43`
  from main `3eb936ca`.

## Method (same FUT-028/033 method as cycles 5–42)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probe ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory; no credential read or printed.
- Probe script `/tmp/tp14_p22_386_probe.py` on server 6, sha256
  `652ed5de64a1443047c733a3e10ae1d0d3d989d13156147957ab7e0cc65440c4` —
  byte-identical copy of the cycle-42 probe (same sha256 as filed in
  TASK-P22-369 evidence). Entry points:
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when
  the cohort is non-empty), `count_event_only_resolved()`,
  `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running,
  MainPID 230899, NRestarts 0 (same PID as cycles 41/42).
- Code measured (sha256 recorded by the probe):
  forecast_tracker.py `2b429615…ea3c2`, db.py `4d945dcd…75b2a`,
  models.py `16794c0f…57b3`, score_repository.py `39ed9216…f5`.

## Live results (first-hand, probe 2026-12-03T02:43:33Z–02:45:03Z)

- **Unscored cohort: 64 before → 0 after.** The sweep RAN this cycle (unlike
  cycle 42's empty cohort): considered 64, scored 64,
  skipped_no_numeric_actual 0, skipped_duplicate 0, event_only_resolved 0.
  The 64 are the daily 02:00-batch rows, 8 targets × 8 days (Nov 26–Dec 3),
  all synthetic; oldest as_of 2026-11-26T02:00:00.001717Z, resolved
  2026-11-27T02:00:00.001717Z (sample forecast_id
  `14cb703d-332c-4d2b-baa4-47e2429aaf71`,
  trading:ETHUSDT:price_variance_24h, observed 222.8).
- **Totals:** scores 1683 → 1747 (+64), forecasts 3351 (before = after),
  outcomes 1747. Consistency sums all reconcile to 1747 (by_target /
  by_evidence_class / by_nominal_level); matured_by_target sum 1331.
  Scores scored in the last 60m: 65 (64 from this sweep + 1 scheduler-scored,
  max_scored_at 02:00:16Z → 02:44:30Z).
- **Forecasts 3265 (cycle 42) → 3351 (+86), reconciled exactly:** 30 from the
  three newest batches (00:59 cycle 11, 01:59 cycle 11, Dec-3 02:00 batch 8)
  + 56 backfilled daily 02:00 rows for Nov 26–Dec 2 (7 days × 8 synthetic
  targets), all created between the cycle-42 probe (00:52Z) and this probe
  (02:43Z) — verified first-hand by a created_at grouping query (97 rows
  created in the last 3h, incl. the 11-row 23:59 cycle already counted in
  cycle 42).
- **Last scheduler cycles produced real forecasts:** 140 forecasts in the
  last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX
  finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity,
  BTC/ETH/SOL variance, VyralX topic volume) in every hour 14:00–01:00Z,
  plus the 02:00 daily batch (8 synthetic rows, as_of exactly
  02:00:00.001717Z). Last three hourly cycles, each 11 rows: 23:59 cycle
  (as_of 23:59:41–23:59:50Z), 00:59 cycle (as_of 00:59:41–00:59:49Z), 01:59
  cycle (as_of 01:59:41–01:59:59Z, rows created through 2026-12-03T02:02:29Z).
  Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the
  standing caveat from prior cycles applies — only the fleet target is
  live-class, synthetic targets are not established as real per-target
  forecasts. Fleet hourly series, 12 live rows in the window; latest 01:59
  prediction 328.0, range 254.1–401.9, model naive@v1.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window
  1000 (row_limit 1000), n_scored_total 1747. (Cycle 42: 0.893.)
- **24h resolved-at window:** n=71, interval_hit_rate 1.0, coverage_80 1.0
  (n=23), coverage_90 1.0 (n=48), MAE 762.47, RMSE 1075.92; live-evidence
  slice n=24, MAE 1.78, interval_hit_rate 1.0. The wide synthetic intervals
  (mean width 5973.34) drive the 1.0 coverage — stated plainly, as in prior
  cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80
  1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21,
  interval_hit_rate 0.6714.
- **Calibration (n_scored 1747):** MAE 798.15, RMSE 960.03, verdict
  underconfident overall; live slice (n=253) verdict overconfident —
  coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval
  width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice
  (n=1494): hit_rate 1.0, coverage_80 1.0.
- **Resolution gap:** forecasts_no_outcome 1604, matured 1331 (expires-at and
  as-of-plus-horizon agree); largest matured buckets
  intelx:research:finding_volume_24h 255, vyralx:trends:topic_volume_24h 253,
  macro ×4 at 108 each, trading ×3 at 109 each.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry
  resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their
  horizon (future-dated); scores are computed only from recorded outcomes,
  never substituted actuals.
- **Probe output:** 93,338 bytes, sha256
  `e1d665244d2e7d4da9c740590077048bd8199ab06c5f4e9460d9089ab32c87e2`
  (server-side `/tmp/m9_p22_362_probe.json`; byte-identical local copy
  verified by sha256).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server:
  64 oldest unscored forecasts scored, cohort empty, accuracy filed)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge.
Board flip rides the coordinator's board PR.

— Muse TP14
