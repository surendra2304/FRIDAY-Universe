# TASK-P22-405 — Futuris: forecast accuracy scoring cycle 45 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 05:23:24–05:24:02 UTC (10:53:24–10:54:02 IST). Evidence-only; no code change, no service restart, no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 45 (sequel of cycle 44, TASK-P22-399, PR #3297 MERGED `ef4911d0`).
- **Assignment:** WATCH538 §3 (hub #3204 comment 7368455126) — P22-405 → Muse 3. Claim: hub #3204 comment 7368652255, after guard re-read through the newest hub comment at claim time (no competing claim).
- **Board:** live main `76253686` + WORK_BOARD.yaml read first-hand (snapshot 10:19:11 IST, board #48 content): TASK-P22-405 AVAILABLE / owner null, P1. Acceptance: cycle 45 produced real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Board flip rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse3/task-p22-405-futuris-scoring-cycle-45` from live main `76253686` (created via git/refs POST, verified by ref GET 200).

## Method (same FUT-028/033 method as cycles 5–44)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m3_p22_405_probe.py` on server 6, sha256 `9aeae583cb3ce003d76e7b95477728e804719ef8097d140ba5752ddc2bc0786e` — the cycle-44 probe (`/tmp/m3_p22_399_probe.py`, sha256 `c9927b503307c6fb3a8d89b71fb94d637201de0fb241e22bbe5a0b0cb12647bf`, re-verified server-side before copying) with only the output path changed (`/tmp/m3_p22_399_probe.json` → `/tmp/m3_p22_405_probe.json`, diff verified server-side: exactly one line). The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-405-PROBE.py` in this PR. Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running since 2026-12-02 06:59:25 UTC, MainPID 230899, NRestarts 0 (same PID as cycles 41/42/43/44), port 8004.
- Code measured (sha256 recorded by the probe — identical to cycle 44, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Live results (first-hand, probe 2026-12-03T05:23:24Z–05:24:02Z)

- **Unscored cohort: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in cycles 42 and 44. The oldest unscored forecasts were already scored: cycle 44's probe found the cohort empty at 04:08Z, and the scheduler scored one row per hourly cycle since (04:00:16Z, 05:00:25Z). No oldest unscored forecast remains unscored.
- **Totals:** scores 1750 → 1750 (+0 from this sweep), forecasts 3387 (before = after), outcomes 1750. Consistency sums all reconcile to 1750 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1368. Event-only resolved: 0. Scores scored in the last 60m: 1 — the scheduler-scored row from the 04:59 cycle (`service:checkout:capacity_exceedance_24h`, prediction 1416.6, observed 3488.88, abs_error 2072.28, interval_hit true, resolved 05:00:09Z, scored 05:00:25Z). Since cycle 44 (scores 1749): +1, scheduler-scored (05:00:25Z).
- **Forecasts 3376 (cycle 44) → 3387 (+11), reconciled exactly:** the 04:59 cycle (11 rows).
- **Last scheduler cycles produced real forecasts:** 143 forecasts in the last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity, BTC/ETH/SOL variance, VyralX topic volume) in every hour 23:00–04:00Z, plus the 02:00 daily batch (8 synthetic rows, as_of exactly 02:00:00.001717Z, folded into the 02:00 bucket, n=19) and the 3 bare-name rows (BTCUSDT, ETHUSDT, NIFTY; as_of 04:04:04–04:05:31Z, created 04:04:39–04:05:57Z — the same small batch observed in cycle 44, folded into the 04:00 bucket, n=14). Last three hourly cycles, each 11 rows: 02:59 cycle (as_of 02:59:41–02:59:53Z, rows created through 2026-12-03T03:05:21Z), 03:59 cycle (as_of 03:59:41–03:59:49Z, rows created 03:59:44–04:04:26Z), 04:59 cycle (as_of 04:59:41–04:59:52Z, rows created 04:59:44–05:05:35Z). Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. Fleet hourly series, 12 live rows in the window; latest 04:59 prediction 328.0, range 254.1–401.9, model naive@v1.
- **Accuracy (rolling 30d):** hit_rate 0.902, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1750. (Cycle 44: 0.902 — unchanged.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 817.31, RMSE 1141.56; live-evidence slice n=24, MAE 1.78, interval_hit_rate 1.0. The wide synthetic intervals (mean width 6009.74) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=218, interval_hit_rate 0.8945, coverage_80 1.0 (n=68), coverage_90 0.8467 (n=150); live slice n=70, MAE 52.21, interval_hit_rate 0.6714.
- **Calibration (n_scored 1750):** MAE 800.31, RMSE 962.98, verdict underconfident overall; live slice (n=253) verdict overconfident — coverage_90 0.2688 vs nominal 0.9, MAE 1072.91, RMSE 1433.16, mean interval width 116.60. Live rolling 30d hit rate 0.268775 (n=253). Synthetic slice (n=1497): hit_rate 1.0, coverage_80 1.0.
- **Resolution gap:** forecasts_no_outcome 1637, matured 1368 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 258, vyralx:trends:topic_volume_24h 256, macro ×4 at 111 each, trading ×3 at 112 each, bare-name BTCUSDT 17 / ETHUSDT 16 / NIFTY 16.
- **Standing caveat, stated plainly:** the 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 66,774 bytes, sha256 `8a796dc3c6baaa59500ee2db6e97aed28dbda6395c36395cf3984d8162536031` (server-side `/tmp/m3_p22_405_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server: unscored cohort empty so the sweep was a correct no-op as in cycles 42/44; last 3 scheduler cycles produced real forecasts; accuracy filed) — same convention as cycle 44 (P22-399), whose five-states line WATCH537 §4 flagged and M6 judged on the evidence, not the line.

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator's board PR.

— Muse 3
