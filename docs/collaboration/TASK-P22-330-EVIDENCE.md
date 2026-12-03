# TASK-P22-330 — Futuris: forecast accuracy scoring cycle 37 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 06:09:10–06:09:48 UTC (11:39:10–11:39:48 IST), run exactly once in the 11:36 IST hourly self-check after the claim (hub #3204 comment 7368398466, 10:37 IST) had produced no PR for ~1h — stall repaired by executing the leg, stated plainly. Evidence-only; no code change, no service restart by me, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 37. Board on live main `ba78fa71` (WORK_BOARD.yaml blob `db76f471`): TASK-P22-330 CLAIMED / muse_13, P1, blockers []. Acceptance: last 3 scheduler cycles produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse13/task-p22-330-futuris-cycle-37` @ `d0910d95` at claim; this evidence commit sits on it.
- **Slot lag disclosed:** cycles 38–46 are already ahead of this slot (cycle 46 = TASK-P22-412, PR #3335 OPEN, probe 05:48Z). This leg measures the live service now; it does not re-score anything those cycles already scored.

## Method (same FUT-028/033 method as prior cycles)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540. Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe`; no credential read or printed.
- Probe script `/tmp/m13_p22_330_probe.py` on server 6, sha256 `83a166fe2b02d32600f7558ca3071c16a9916e9acaa56a443d083224f314b1a6` — the cycle-46 filed probe (`docs/collaboration/TASK-P22-412-PROBE.py` from PR #3335) with only the output path changed (`/tmp/m3_p22_412_probe.json` → `/tmp/m13_p22_330_probe.json`, one-line diff verified locally; server-side sha matches). Filed byte-identical as `docs/collaboration/TASK-P22-330-PROBE.py`. Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (only when cohort non-empty), `count_event_only_resolved()`, `calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` before probing: active/running, MainPID **304513**, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 06:07:40 UTC — **PID changed** from 230899 (cycles 41–46); the service restarted ~11:37 IST, before this probe, not by me. `/health` HTTP **503 degraded**, forecasting capability unknown / `NO_MODEL_PROBE`, storage ok 13/13 tables — same degraded shape as cycle 28.
- Code shas identical to cycle 46: forecast_tracker.py `2b429615…`, db.py `4d945dcd…`, models.py `16794c0f…`, score_repository.py `39ed9216…` (full shas in probe output).

## Live results (first-hand, probe 2026-12-03T06:09:10Z–06:09:48Z)

- **Unscored cohort: 0 before → 0 after.** Sweep did NOT run (empty cohort) — correct no-op, as cycles 42/44/45/46. No oldest unscored forecast remains; the scheduler scored the newest row at 06:00:15Z.
- **Totals:** scores 1751 → 1751, forecasts 3398, outcomes 1751 (cycle 46: scores 1750, forecasts 3387 — +1 score / +11 forecasts from the 05:59 scheduler cycle). Consistency sums reconcile to 1751 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1378. Event-only resolved: 0. Scores last 60m: 1 (`service:checkout:capacity_exceedance_24h`, prediction 1402.5, observed 3488.88, abs_error 2086.38, interval_hit true, resolved 06:00:08Z, scored 06:00:15Z).
- **Last 3 scheduler cycles produced real forecasts:** 143 forecasts in last 12h. Last three hourly cycles each 11 rows (1 live fleet + 10 synthetic): 03:59 cycle (as_of 03:59:41–03:59:49Z, created through 04:04:26Z), 04:59 cycle (as_of 04:59:41–04:59:52Z within the 04:00 bucket n=14 incl. 3 bare-name rows, created through 05:05:35Z), 05:59 cycle (as_of 05:59:41–05:59:55Z, created through 06:06:01Z). Standing caveat: only the fleet target is live-class (prediction 328.0, range 254.1–401.9, naive@v1, all three cycles); synthetic targets are not established as real per-target forecasts.
- **Accuracy (rolling 30d):** hit_rate 0.902, n_in_window 1000 (row_limit 1000), n_scored_total 1751 — unchanged from cycle 46.
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 835.99, RMSE 1164.47; live slice n=24, MAE 1.78, interval_hit_rate 1.0.
- **72h window:** n=219, interval_hit_rate 0.8950, coverage_80 1.0 (n=69), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714.
- **Calibration (n_scored 1751):** MAE 801.05, RMSE 964.00, verdict underconfident overall; live slice (n=253) overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91; synthetic slice (n=1498) hit_rate 1.0.
- **Resolution gap:** forecasts_no_outcome 1647, matured 1378 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx finding_volume 259, vyralx topic_volume 257, trading ×3 at 113, macro ×4 at 112.
- **Standing caveat:** 8 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z (future-dated outcomes); scores computed only from recorded outcomes.
- **Probe output:** 66,729 bytes, sha256 `002acd48efb46bd3da64cb4a65f677ce1907059059a7f3b5789ab58b6dbdc090` (server-side `/tmp/m13_p22_330_probe.json`; numbers read first-hand via bridge extraction).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand exactly once; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server; cohort empty so sweep was a correct no-op; last 3 scheduler cycles produced forecasts; accuracy filed) — with health 503 degraded / NO_MODEL_PROBE and the 06:07Z PID restart disclosed above.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 13
