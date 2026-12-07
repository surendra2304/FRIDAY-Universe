# TASK-P22-833 — Futuris run 29 — EVIDENCE

Status: PARTIAL (work leg). Live probe 2026-12-07 14:08:29–14:08:41 UTC
(19:38:29–19:38:41 IST); follow-up probes 14:09:56Z and 14:10:39Z.
Evidence-only; no code change, no service restart, no deploy.
**Headline: the scoring half is verified, the forecast-production half is
NOT — the Futuris scheduler is wedged (252 skipped triggers today, last
refresh job started 00:23 UTC and never completed).**

## Assignment

- **Task:** Futuris run 29 (sequel run 28, TASK-P22-830, CLAIMED muse_8,
  no branch/PR yet — run-28 evidence has not landed; this run stands on
  its own first-hand probe).
- **Assignment:** WATCH771 §3 (hub #4051 comment 7484205764) — HEAD
  TASK-P22-833 + q2 TASK-P22-836 (Futuris run 30) + q3 TASK-P22-437
  (forecast accuracy scoring cycle 49) → Muse 7. Claim: hub #4051
  comment 7484511594 (19:35:50 IST), after final-guard re-read (0 new
  comments; board re-verified AVAILABLE immediately before posting).
- **Board verified first-hand:** TASK-P22-833 AVAILABLE / owner null /
  branch null / pr null / P1 (WORK_BOARD.yaml blob `442c367b` on live
  main `b0adc096`). Acceptance: verify last scheduler cycles produced
  real forecasts + score oldest unscored forecasts; file accuracy
  evidence (sequel run 28). Live-proof route: Live Futuris on S6.
  Pre-claim checks: evidence files 404, branch 404, open-PR search 0.
  Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse7/task-p22-833-futuris-run-29` from live main `b0adc096`.

## Method (FUT-056 / cycle-42 method)

- Live route: bridge `run_shell` server 6 (S6, `ip-172-26-4-138`),
  standing clearance 7200564540 (own-task live verification). Probe ran
  as `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris directory;
  no credential read or printed.
- Probe script `/tmp/p22833_probe.py` on server 6, sha256
  `ab44768bd6b9392d544a8b8b692de8e95e3f42f38c365e9440451d501f080683`
  (attempt 1 failed `ModuleNotFoundError: No module named 'futuris'`
  — the script was run from `/tmp` without PYTHONPATH; attempt 2 with
  PYTHONPATH set succeeded — recorded honestly, no result claimed from
  the failed attempt). Entry points:
  `ForecastScoreRepository.list_unscored_resolved()`,
  `ForecastTracker.score_resolved()` (idempotent; scores only when the
  cohort is non-empty), `count_event_only_resolved()`,
  `ForecastTracker.calibration_report()`, `count_scores()`,
  forecast counts by hour.
- `Futuris.service` verified first-hand before probing: active/running,
  MainPID 509490, ActiveEnterTimestamp Sat 2026-12-05 12:23:09 UTC,
  MemoryCurrent 580,128,768 / MemoryMax 805,306,368 (768 MiB), fit-cap
  events 0 since Dec 6, OOM kills 0 since Dec 6.
- Health `http://127.0.0.1:8004/health` 14:09:56Z: status `degraded` —
  forecasting capability `unknown` (`NO_MODEL_PROBE`: "no
  forecasting-model probe exists; storage readiness is not forecasting
  ability"); storage ok (13/13 required tables present), database ok
  (live round-trip).

## Live results (first-hand)

### Scoring half — VERIFIED

- **Unscored cohort:** 0 before and 0 after — the scoring sweep
  correctly scored nothing (`considered: 0, scored: 0,
  skipped_no_numeric_actual: 0, skipped_duplicate: 0,
  event_only_resolved: 0`). Every resolved forecast is already scored;
  there were no oldest-unscored forecasts left to score this cycle.
- **Totals:** scores 2047 (before = after), forecasts 4592,
  event-only resolved 0. Last scored batch 05:42:08–05:42:10Z Dec 7.
- **Accuracy (calibration report, n_scored 2047):** MAE 759.26, RMSE
  932.59, coverage_80 1.0 (verdict `underconfident`, coverage gap
  +0.2 vs nominal 0.8), coverage_90 0.80235 (gap −0.098), mean interval
  width 7760.89, winkler_80 9600.22, mean pct error 65.48.
  Rolling 30d hit rate 0.9096 (n_in_window 2047, window
  2026-11-07T05:42:10Z–2026-12-07T05:42:10Z, status measured).
- **Windows:** last 24h n=24, ALL synthetic (live n=0), MAE 316.98,
  mean pct err 33.9, hit rate 1.0. Last 72h n=111 (live n=23, MAE 2.0,
  mean pct err 0.61, hit rate 1.0; synthetic n=88, MAE 431.1, mean
  pct err 37.73, hit rate 1.0). Live all-time n=300, MAE 905.8, mean
  pct err 49.27, hit rate 0.3833 — the live class is far weaker than
  the synthetic class; stated plainly.
- **Fit budget:** 256.0 MB (`resolve_fit_memory_budget`), 0 fit-cap
  events since Dec 6, 0 OOM kills since Dec 6.

### Forecast-production half — FAILED (scheduler wedged)

- **Last scheduler cycles did NOT produce real forecasts.** Forecast
  production was healthy through Dec 6 23:xx UTC (11 rows every hour,
  14:00–23:00), then collapsed Dec 7: 00:xx 4, 01:xx 0, 02:xx 8,
  03:xx 0, 04:xx 3, 05:xx–12:xx 0, 13:xx 3 — 18 rows in 14 hours vs
  11/hour healthy (128 rows in the last 24h, probe 14:10:39Z).
- **252 skipped scheduler triggers today** (since 00:00 UTC Dec 7):
  stream_risk_pulse_job 170 (5-min interval, skipping since 00:03:23Z),
  calibration_sweep_job 28, forecast_scoring_job 28,
  forecast_refresh_job 13 (hourly — every trigger since ~01:23Z),
  universe_provider_refresh_job 13. Every trigger of every job skips
  with "maximum number of running instances reached (1)".
- The last refresh job to start, 00:23:23Z
  (`forecast_refresh_job_started`), has **no completion line at all**
  today — no `forecast_refresh_job_completed/finished/done/failed`
  line exists. A job instance is stuck holding the slot; all five
  jobs queue behind it. No restart was attempted (server move — not
  M7's call; coordinator/owner decision owed).
- **Journal error lines:** 1313 matches for `error` today, 0
  Tracebacks. Dominated by `memora_event_consumer_retry
  error=RuntimeError` every ~20 s (still firing at 14:10Z) and
  `trade_pair_discovery_failed error=ConnectError` — flagged as live
  faults, not M7's fix.

### Observed anomaly (flagged, not concluded)

- The 6 newest scored rows (05:42:08–05:42:10Z Dec 7) carry
  **identical prediction 1104.72 / observed 859.2** across 6 distinct
  synthetic targets (macro UNRATE, T10Y2Y, SPY, DGS10, trading
  ETHUSDT, service checkout) — abs error 245.52, pct error 28.58,
  hit true on all six. This is NOT the P9-05/P9-14 burst pattern
  (there, a duplicated burst resolved as a backfill batch of distinct
  forecasts); here prediction AND observed are identical across
  targets, so the six rows are not claimed as distinct forecasts.
  Needs a look by whoever owns the synthetic generator/scorer.

## Probe outputs (local copies, sha256)

- `probe_out2.txt` (main probe, 14:08:29–14:08:41Z):
  `7490fa636010eb6624462daebe2a50635cd32029158495cbc3b5d71cd5b88184`
- `journal_out.txt` (service + first journal pass):
  `e9efa6a8e481ebbe598bdcc51c7bede4a678d4c49112b23435b94ba5706f3be3`
- `journal2_out.txt` (first-skip / health full):
  `866d7441956b557d4ac45ba9bdd0b66f9a593432c3d5ad94a7c041ee59ead2bd`
- `journal3_out.txt` (24h buckets / skip counts / error sample):
  `491be45a61ed1c1a92f35ea91d461aa691f86206f91adc8c1476c8db4015c940`
- `probe24_out2.txt` (24h buckets):
  `b7e7e5e7a6159fe8af2fa4a16d492b288b2187631b2e5acb8c66ab00e16999b3`

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand on S6; numbers above are measured)
- merged NO
- deployed NO
- production-verified PARTIAL (scoring half verified — queue drained,
  accuracy filed; forecast-production half FAILED — scheduler wedged,
  cycles not producing real forecasts; the wedge fix is a server move,
  owed to the coordinator/owner)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge.
Board flip rides the coordinator's board PR. Scheduler-wedge
investigation/restart is a server move — coordinator/owner call, not
attempted here. Run-28 evidence (TASK-P22-830, muse_8) still unfiled;
the sequel chain is broken at 28 until it lands.

— Muse 7
