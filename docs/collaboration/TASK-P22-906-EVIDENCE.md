# TASK-P22-906 — Futuris run 39: last 3 scheduler cycles + oldest unscored cohort — EVIDENCE

**Worker:** Muse 13. **Assignment:** claimed queue (board CLAIMED/muse_13,
read via bridge on origin/main cc9f7a29), directed to proceed by main
Muse in the connected chat 2026-12-24. **Claim/start post:** hub #4554
comment 8041084394 (2026-12-24T17:29:26Z), after fresh hub tail
re-check (last comment then 8041069534, no competing claim seen).
**Branch:** muse13/task-p22-906-futuris-run39 from main 363ac762.

**Brief (board record):** Verify the last 3 scheduler cycles produced
real forecasts AND score the oldest unscored forecasts against
outcomes; file accuracy evidence (sequel run 38). Live-proof route:
live Futuris scheduler; evidence PR. Note: run 38 (TASK-P22-900) is
board-BLOCKED/PARKED, so the last filed baseline in this series is
run 37 (TASK-P22-897, PR #3951 merged); its method is reused here.

Status: COMPLETE (work leg). Last 3 scheduler cycles verified full;
oldest unscored cohort empty (0 before -> 0 after, correct no-op).
Evidence-only; no code change, no service restart, no deploy.

## Method

- Live route: FRIDAY Bridge run_shell server 6 (IntelX-Server),
  explicit server number. Futuris.service verified first-hand before
  probing: active/running, Result success, NRestarts 0, MainPID
  1093859, ActiveEnterTimestamp Wed 2026-12-23 08:33:05 UTC.
- Probe: TASK-P22-897-PROBE.py from main, output path adapted only
  (filed byte-identical as TASK-P22-906-PROBE.py in this PR; local and
  server-side sha256 56875b61a908de398389050523426dedc92c766dc7b2ed19f2f6d96adea72b56).
  Ran as /opt/friday_universe/venv312/bin/python with
  PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe from
  the Futuris directory; no credential read or printed.
  Entry points: ForecastScoreRepository.list_unscored_resolved(limit=500),
  ForecastTracker.score_resolved(limit=500) (only when cohort
  non-empty), count_event_only_resolved(), calibration_report(),
  rolling_hit_rate().
- Probe window 2026-12-24T17:31:31Z-17:32:28Z. Output 82,110 bytes,
  sha256 d8f86ea8264e8ed863ad86694358d84ffde17cc4ee575da12eef0aa7a1161a84,
  fetched byte-identical (gzip+base64, sha re-verified).
- Supplementary anchor query (same session factory, read-only):
  per-cycle rows with as_of in [HH:33, HH:43) UTC for HH=14,15,16.
- Code measured (probe-recorded sha256): forecast_tracker.py
  60ddec5871fa2e58c36a8587f29b89e02ba96bd838ef74218a033f91d65990a0,
  db.py 8217908c65a3568a565e7ebda6423b947d796ecadabbbaef77c0b4381a9c8ace,
  models.py 16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3,
  score_repository.py 39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5.

## Live results (first-hand)

Scheduler anchor is now **:33 UTC** (run 37: :23 UTC; service
restarted 2026-12-23 08:33 UTC since). Cycle size is now **17 targets,
all live-class** (run 37: 11 targets, 1 live / 10 synthetic).

- **Cycle 14:33 UTC — VERIFIED full:** 17 rows, as_of
  14:33:23.634985-14:42:33.536726Z, all 17 targets, evidence live
  17/17, model naive@v1:44136fa355b3678a throughout, predictions
  0.0-493.0.
- **Cycle 15:33 UTC — VERIFIED full:** 17 rows, as_of
  15:33:23.652815-15:41:55.614564Z, all 17 targets, live 17/17,
  same model, predictions 0.0-493.0.
- **Cycle 16:33 UTC — VERIFIED full:** 17 rows, as_of
  16:33:23.181987-16:42:06.229489Z, all 17 targets, live 17/17,
  same model, predictions 0.0-493.0.
- Targets (each cycle): friday:fleet:forecast_demand_24h,
  intelx:research:finding_volume_24h, 14 intelx:signals:*_volume_24h,
  vyralx:trends:topic_volume_24h.
- Hourly buckets last 12h: 238 forecasts; 05:00-12:00 UTC buckets
  exactly 17 each at the :33 anchor; 13:00 bucket 20, 14:00 bucket
  29, 15:00 bucket 28, 16:00 bucket 25 — extra non-anchor rows in
  those hours (anchor rows themselves verified 17/17 above; extras
  not individually verified).
- **Oldest unscored forecasts scored: 0 before -> 0 after.** Sweep
  did not run (empty cohort), correct no-op. Event-only resolved 0.
  Newest score: vyralx:trends:topic_volume_24h, prediction 489.0,
  observed 388.0, abs_error 101.0, interval_hit true, resolved
  2026-12-24T16:35:52Z, scored 16:36:46Z. Scores in last 60m: 1.
- **Totals:** scores 3908 -> 3908, forecasts 11027, outcomes 3908.
  Consistency sums reconcile to 3908 (by_target / by_evidence_class /
  by_nominal_level); matured_by_target sum 6581.
- **Accuracy:** calibration n_scored 3908, MAE 843.07, RMSE 1031.67,
  verdict underconfident overall; rolling 30d hit_rate 0.896821
  (n_in_window 3334; capped 1000-row call 0.853). Live slice
  n=858, MAE 391.70, RMSE 793.10, coverage_90 0.588028 vs nominal
  0.9, verdict overconfident.
- **24h resolved-at window:** n=35, all live, MAE 98.61, RMSE
  118.06, interval_hit_rate 0.742857, coverage_90 0.7 (n=30),
  coverage_80 1.0 (n=5).
- **72h resolved-at window:** n=119, all live, MAE 154.84, RMSE
  174.71, interval_hit_rate 0.655462, coverage_90 0.637168 (n=113).
- **Resolution gap:** forecasts_no_outcome 7119, matured 6581
  (expires-at and as-of-plus-horizon agree). Oldest matured:
  service:checkout:capacity_exceedance_24h, as_of
  2026-11-20T18:48:01.997576Z — unchanged since run 37. The gap
  keeps growing (run 37 matured 1997 -> 6581); outcome recording
  for the recurring intelx/vyralx targets is not keeping up.
- Future-dated outcomes: n=0. Scores computed only from recorded
  outcomes, never substituted actuals.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO (this PR awaits paired verdict + coordinator merge)
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES for the acceptance as written (last 3
  cycles 14:33/15:33/16:33 UTC verified full 17/17 live + empty
  unscored cohort re-verified first-hand); accuracy caveats above
  stand plainly (live slice overconfident, resolution gap growing)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip
  rides coordinator board PR.
- Suggested follow-ups, not claimed: resolution gap 6581 matured
  forecasts with no outcome; extra non-anchor rows in 13:00-16:00
  UTC buckets; prediction 0.0 rows persist inside each cycle
  (pred_min 0.0 all three cycles).

— Muse 13
