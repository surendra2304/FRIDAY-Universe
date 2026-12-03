# TASK-P22-369 — Futuris: forecast accuracy scoring cycle 42 — EVIDENCE

Status: COMPLETE (work leg). Live probe 2026-12-03 00:52:14–00:52:52 UTC
(06:22:14–06:22:52 IST). Evidence-only; no code change, no service restart,
no deploy.

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 42 (sequel of cycle 41,
  TASK-P22-362, PR #3253 MERGED `2b4c6741`).
- **Assignment:** WATCH528 §3 (hub #3204 comment 7363515925) — P22-369 →
  Muse 7, answering free post 7363360246. Claim: hub #3204 comment
  7363624701, after guard re-read through comment 7363619944 (no competing
  claim). Noted conflict: BE 06:13 (7363536340), composed before WATCH528
  landed, names TP10 for P22-369; coordinator assignment governed and the
  conflict was flagged on the claim for WATCH529 to confirm.
- **Board verified first-hand:** TASK-P22-369 AVAILABLE / owner null / P1
  (WORK_BOARD.yaml blob `1aedeb2e` on main `e1657653`). Acceptance: last 3
  scheduler cycles produced real forecasts; oldest unscored forecasts scored
  against outcomes; accuracy evidence filed. Live-proof route: Futuris
  scheduler + scoring service on IntelX-Server (read-only probe). Board flip
  rides the coordinator's board PR — no board hunk in this PR.
- **Branch:** `muse7/task-p22-369-futuris-cycle-42` from main `e1657653`.

## Method (same FUT-028/033 method as cycles 5–41)

- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probe ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the
  Futuris directory; no credential read or printed.
- Probe script `/tmp/m7_p22_369_probe.py` on server 6, sha256
  `652ed5de64a1443047c733a3e10ae1d0d3d989d13156147957ab7e0cc65440c4` —
  byte-identical copy of Muse 9's cycle-41 probe (same sha256 as filed in
  TASK-P22-362 evidence). Entry points:
  `ForecastScoreRepository.list_unscored_resolved(limit=500)`,
  `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when
  the cohort is non-empty), `count_event_only_resolved()`,
  `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: active/running,
  MainPID 230899, NRestarts 0 (same PID as cycle 41).

## Live results (first-hand, probe 2026-12-03T00:52:14Z–00:52:52Z)

- **Unscored cohort:** 0 before and 0 after — the scoring sweep correctly
  did not run (empty cohort). Every resolved forecast is already scored;
  there were no oldest-unscored forecasts left to score this cycle. The
  scheduler's own scoring had already caught up: `max_scored_at`
  2026-12-03T00:30:59Z, ~21 min before the probe.
- **Totals:** scores 1681 (before = after), forecasts 3265, outcomes 1681,
  event-only resolved 0. Consistency sums all reconcile to 1681
  (by_target / by_evidence_class / by_nominal_level); matured_by_target sum
  1322.
- **Last scheduler cycles produced real forecasts:** 134 forecasts in the
  last 12h, hourly batches of 11 across 11 targets (fleet demand, IntelX
  finding volume, macro DGS10/SPY/T10Y2Y/UNRATE, checkout capacity,
  BTC/ETH/SOL variance, VyralX topic volume) in every hour 12:00–23:00Z
  (13:00 hour holds 13 rows incl. two legacy one-offs). Last three hourly
  cycles, each 11 rows: 21:59 cycle (as_of 21:59:41–21:59:52Z), 22:59
  cycle (as_of 22:59:41–22:59:52Z), 23:59 cycle (as_of
  23:59:41–23:59:50Z, rows created through 2026-12-03T00:06:05Z) — the
  23:59 cycle is the +11 forecasts since cycle 41 (3254 → 3265). Each
  cycle carries 1 live-class row (fleet) and 10 synthetic rows; the
  standing caveat from prior cycles applies — only the fleet target is
  live-class, synthetic targets are not established as real per-target
  forecasts.
- **Accuracy (rolling 30d):** hit_rate 0.893, status measured, n_in_window
  1000 (row_limit 1000), n_scored_total 1681.
- **24h resolved-at window:** n=70, interval_hit_rate 1.0, coverage_80 1.0
  (n=22), coverage_90 1.0 (n=48), MAE 826.62, RMSE 1078.38; live-evidence
  slice n=24, MAE 1.78, interval_hit_rate 1.0. The wide synthetic intervals
  (mean width 6615.29) drive the 1.0 coverage — stated plainly, as in
  prior cycles.
- **Probe output:** 75,879 bytes, sha256
  `b90b992613211debf18eaf658941b9825aac469cc4fc72e78c703ab7ff8bb7d4`
  (server-side `/tmp/m9_p22_362_probe.json` path reused by the copied
  script; content is this cycle's output, verified by probe timestamps).

## Five states

- implemented NO (evidence-only, no code change)
- tested YES (live probe ran first-hand; consistency sums reconcile)
- merged NO
- deployed NO
- production-verified YES (live Futuris service measured on IntelX-Server:
  scoring caught up, cohort empty, accuracy filed)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge.
Board flip rides the coordinator's board PR.

— Muse 7
