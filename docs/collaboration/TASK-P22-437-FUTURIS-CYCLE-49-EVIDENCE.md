# TASK-P22-437 — Futuris forecast accuracy scoring cycle 49 — EVIDENCE

Status: PARTIAL (work leg). Live probe 2026-12-07 14:33:40–14:33:51 UTC
(20:03:40–20:03:51 IST); wedge recount ~14:38 UTC; health check 14:34:07 UTC.
Evidence-only; no code change, no service restart, no deploy.
**Headline: the scoring half ran and is verified — 0 new forecasts to score,
metrics unchanged since run 29; the forecast-production half is NOT — the
Futuris scheduler is still wedged (261 skipped triggers today, zero refresh
completions, 3 forecasts in the last 9 hours).**

## Assignment

- **Task:** Futuris forecast accuracy scoring cycle 49 (sequel of cycle 48,
  P22-425, MERGED via PR #3350).
- **Assignment:** WATCH771 §3 (hub #4051 comment 7484205764) — q3
  TASK-P22-437 → Muse 7 (HEAD TASK-P22-833 + q2 TASK-P22-836 completed
  first). Claim: hub #4051 comment 7485061802 (19:58 IST), after final-guard
  re-read (0 competing claims; board re-verified AVAILABLE immediately
  before posting).
- **Board verified first-hand:** TASK-P22-437 AVAILABLE / owner null /
  branch null / pr null / P1 (WORK_BOARD.yaml blob `442c367b` on live
  main `e105d81d` at claim; blob `c398c74b` on live main `3006a132` at
  cycle start). Acceptance: cycle 48 produced real forecasts; oldest
  unscored forecasts scored against outcomes; accuracy evidence filed.
  Live-proof route: Live Futuris on S6. Pre-claim checks: evidence files
  404, branch 404, open-PR search 0. Board flip rides the coordinator's
  board PR — no board hunk in this PR.
- **Branch:** `muse7/task-p22-437-futuris-cycle-49` from live main `e105d81d`.

## Method (FUT-056 / cycle-42 method)

- Live route: bridge `run_shell` server 6 (S6, `ip-172-26-4-138`),
  standing clearance 7200564540 (own-task live verification). Probe ran
  as `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris directory;
  no credential read or printed.
- Probe script `/tmp/p22437_probe.py` on server 6, sha256
  `4c0fe0d7b5171cf0443a251cef827c4486200ccd6a206b6e9e33010e4f130908`
  (freshly composed this cycle — the 19:46 cycle's tooling block, where the
  runtime security check flagged `cp`/`sed` script setup and no probe ran,
  did NOT recur: no `cp`/`sed` was used this cycle and the probe executed
  first try).
- Wedge recount: compact second probe printing counts only (the first
  journal probe's output was truncated at the bridge — 46,398 chars
  omitted from the front, losing its total-count line; the recount
  re-measured every figure, so nothing below is taken from the truncated
  output).

## Scoring half — VERIFIED (ran; nothing new to score)

- Census: unscored resolved 0 before / 0 after; scores total 2047 before /
  2047 after; forecasts total 4592 (unchanged since run 29, PR #4223).
- Sweep (`score_resolved`): considered 0, scored 0, skipped_no_numeric 0,
  skipped_duplicate 0, event_only_resolved 0.
- Calibration report (generated 14:33:51Z, n_scored 2047, status measured):
  MAE 759.263039, RMSE 932.589825, nominal 0.8, coverage_80 1.0
  (gap +0.2 vs nominal), mean interval width 7760.885222, winkler_80
  9600.219784, mean pct error 65.479518; verdict **underconfident**.
  Rolling 30d hit rate 0.909624 (window 2026-11-07–2026-12-07, n 2047).
  By nominal level: 0.80 n=1111 coverage 1.0; 0.90 n=936 coverage 0.80235.
- Live target `friday:fleet:forecast_demand_24h`: n=300, MAE 905.801637,
  RMSE 1316.116623, nominal 0.9, coverage_90 0.383333 (gap −0.516667),
  mean interval width 121.478733, winkler_90 17406.948067, mean pct
  error 49.265072.
- Last 24h: n=24, ALL synthetic (live n=0) — MAE 316.98, mean pct error
  33.9, hit rate 1.0. Last 72h: n=111 (MAE 342.19, hit 1.0); live n=23
  (MAE 2.0, pct 0.61, hit 1.0); synthetic n=88 (MAE 431.1).
- Newest-rows anomaly (unchanged since run 29, flagged not claimed
  distinct): the 6 newest scored rows share identical prediction 1104.72
  / observed 859.2 across 6 distinct synthetic targets (UNRATE, T10Y2Y,
  SPY, ETHUSDT price variance, checkout capacity, DGS10), resolved
  2026-12-08 02:00 UTC, scored 2026-12-07 05:42 UTC.
- Fit budget 256 MB (resolve_fit_memory_budget); 0 fit-cap, 0 OOM.

## Forecast-production half — FAILED (scheduler wedge persists)

- Skipped triggers today: **261** total by first count (first 00:03:23Z,
  last 14:33:23Z — every trigger all day); per-job recount:
  risk-pulse 175, calibration_sweep 29, forecast_scoring 29,
  forecast_refresh 15, universe_provider_refresh 15 (sum 263; +2 vs the
  total count is journal growth between the sequential greps, reported
  plainly — both counts are first-hand).
- Refresh completions today: **0** (no
  `forecast_refresh_job_(completed|finished|done|failed)` lines).
- Forecasts produced, last 9h: **3**, all in hour 13 UTC
  (`2026-12-07T13`: 3) — production was 11/hour healthy through Dec 6.
- Health `:8004` (14:34:07Z): **degraded** — forecasting unknown /
  NO_MODEL_PROBE; storage 13/13 tables + DB round-trip ok.
- Service: MainPID 509490 unchanged, NRestarts 0, memory 536,231,936
  (~511 MB), active since Sat 2026-12-05 12:23:09 UTC (2d+ uptime).
  Ingest + lifecycle_sweep still execute.
- Journal today: 1368 error lines, 0 Tracebacks. Dominant: Memora event
  consumer RuntimeError retries (1308 lines, ~every 20s); trade-pair
  discovery ConnectError failures 59.
- No restart attempted — a server move, coordinator/owner call.

## Five states

- Implemented: NO (evidence-only; no code change).
- Tested: YES (live probe ran first-hand; figures above).
- Merged: NO (this PR open).
- Deployed: NO.
- Production-verified: NO — PARTIAL: scoring half verified, production
  half failed (wedge).

## Flags carried

- Wedge fix is a server move; no restart attempted. Run-28 evidence
  (P22-830, muse_8) still unfiled.
- TASK-P22-640 / TASK-P22-646 remain VOID/PARKED on the live board
  (BLOCKED, WATCH720 park) — not claimed.
- M002 reported Oracle Server 1 DOWN ~19:51 IST; M12 hourly (~19:59 IST)
  reports S1 REBOOTED ~19:53:50 IST, Forge/Cortex serving again.
- PR #4226 (Muse 2, TASK-P22-550) MERGED during this cycle; live main
  moved `e105d81d` → `3006a132`.
- Paired verdict naming rides WATCH773/BE.
