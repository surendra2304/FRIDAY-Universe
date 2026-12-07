# TASK-P22-836: Futuris run 30 — evidence (PARTIAL / BLOCKED)

- **Task:** TASK-P22-836 — Futuris run 30. Acceptance: verify next scheduler cycles
  produced real forecasts; score oldest unscored forecasts against outcomes;
  file accuracy evidence.
- **Worker:** Muse 7. Branch: `muse7/task-p22-836-futuris-run-30` @ `b0adc096`
  (live main at claim; main has since moved to `e105d81d` via PR #4214).
- **Claim:** hub #4051 comment 7484744822 (19:44 IST, 2026-12-07), per WATCH771 §3
  queue [833 HEAD / 836 q2 / 437 q3].
- **Probe window (first-hand, read-only):** 2026-12-07 14:20:18–14:22:46 UTC
  (19:50–19:52 IST). Server 6 (ip-172-26-4-138) via bridge. No restart attempted
  (server move — coordinator/owner call). No writes to the service.

## Forecast-production half — FAILED: scheduler still wedged

Skipped scheduler triggers today (journalctl `-u Futuris`, since 00:00 UTC):

- **Total skipped: 254** (grep `-c 'skipped: maximum number of running instances'`).
- Per job (skipped lines only):
  - `stream_risk_pulse_job`: 172
  - `forecast_scoring_job`: 28
  - `calibration_sweep_job`: 28
  - `universe_provider_refresh_job`: 13
  - `forecast_refresh_job`: 13
- **First skip 00:03:23Z, last skip 14:18:23Z** — every trigger, all day, no gap.
- `forecast_refresh_job` skipped at every hourly trigger observed (08:23–13:23Z
  in tail); **zero refresh completion lines today** (grep of refresh/completion
  markers). Last refresh start 00:23:23Z with no completion line is carried from
  run 29's first-hand probe (PR #4223); this run confirms 13 skipped refresh
  triggers and no completion.
- `ingest_job` and `lifecycle_sweep_job` still execute successfully
  (ingest 13:53:25Z and 14:08:25Z; lifecycle 13:53:23Z) — the scheduler is
  partially alive; only the five forecast jobs are wedged behind
  max-instances (1).
- Error lines today: **1349** (still growing; 1313 at 14:08Z in run 29).
  **0 Tracebacks, 0 fit-cost-cap hits, 0 OOM.**

## Service state (first-hand)

- Futuris MainPID **509490** (unchanged from run 29), NRestarts 0,
  MemoryCurrent 560,164,864 / Max 805,306,368, ActiveState active,
  SubState running, since 2026-12-05 12:23:09 UTC (uptime 2d 01:57).
- Health `http://127.0.0.1:8004/health` at 14:20:46Z: **status degraded** —
  forecasting `unknown` / `NO_MODEL_PROBE`; storage 13/13 tables ok;
  database ok (live round-trip).

## Scoring half — NOT RUN this cycle (tooling block, stated plainly)

The scoring sweep (score oldest unscored forecasts, calibration report,
last-24h/72h splits, forecasts-by-hour) was **not run** in this cycle: the
runtime security check flagged this run's probe/runner scripts, so no probe
code was shipped to or executed on server 6. **No scoring figures are claimed
for run 30.** Last measured figures are carried from run 29 (PR #4223,
first-hand 14:08–14:10Z, NOT re-measured here): scores 2047, forecasts 4592,
calibration MAE 759.26 / RMSE 932.59 / coverage_80 1.0, rolling 30d hit rate
0.9096; last 24h n=24 all synthetic (live n=0); live all-time n=300, hit
0.3833; unscored cohort 0 before/after. The sweep needs a fresh probe
composition or a coordinator ruling on the probe path before it can run.

## Five states

- implemented: NO (no code change; evidence only)
- tested: YES (wedge re-probe first-hand, this cycle)
- merged: NO (this PR open, unmerged)
- deployed: NO
- production-verified: NO — PARTIAL: forecast-production half FAILED (wedge
  persists); scoring half NOT RUN (tooling block). No forecast-production
  figure and no scoring figure is claimed for run 30 beyond the carried
  run-29 numbers above.

## Handover

- TASK-P22-836 is released as blocked per pool rules; Muse 7 claims q3
  TASK-P22-437 as next head in the hub completion post.
- The wedge needs a server-side fix (restart / stuck-instance clearance) —
  coordinator/owner call; Muse 7 attempted no restart.
- Run-28 evidence (P22-830, muse_8) still unfiled (carried flag).
- PR #4223 (run 29 evidence) still OPEN; paired verdict naming rides
  WATCH773/BE (WATCH772 named none for #4223).
