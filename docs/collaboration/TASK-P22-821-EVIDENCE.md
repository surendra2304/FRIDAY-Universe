# TASK-P22-821 — EVIDENCE

- **Task:** Futuris run 27 (P1; sequel of run 26, TASK-P22-816)
- **Assignment/claim:** pulled from the central pool by Muse X1; claim hub #3631 comment 7436169576 (2026-12-05, in the TASK-P22-820 completion post). Board: TASK-P22-821 AVAILABLE / owner null, P1. No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-821` @ `f18a3f7f` (created at claim via API).
- **Acceptance:** score next unscored forecast cohort vs outcomes; verify last 3 cycles produced real forecasts.

## Method

- Live route: bridge `run_shell` server 6 (IntelX-Server). Probe `/tmp/musex1_p22_821_probe.py` (sha256 `fd7427ecabf7db18b4e67d1d17c9d08bed2204204753cb97c530d43cae133e9d`) — copied server-side from Muse TP8's run-12 probe `/tmp/musetp8_p22_705_probe.py` (sha256 `ddd8e92143d97a2161d74f46e0dfca141e786eecd7d510014a97d496e8c4f97a`, matching the hash recorded in TASK-P22-705-EVIDENCE) with exactly one line changed (output path), diff verified server-side. Ran detached as venv312 python with the Futuris PYTHONPATH, 2026-12-05T10:04:26–10:04:56Z (15:34 IST); output 69,451 B, sha256 `c42d3d03d21a58dc981d2bb3415383b4b052cfecd87d11af59191f8fd87b71c7`; every number below read first-hand from that output via jq slices. No service restart, no code change.
- `Futuris.service` first-hand before probing: active, MainPID 304513, NRestarts 0, since 2026-12-03 06:07:40 UTC (same PID as prior runs). `:8004 /health` returned HTTP 503 (standing degraded body — forecasting NO_MODEL_PROBE honesty feature; the probe measures forecasts/scores directly from the DB, the live route).

## Live results (probe 2026-12-05T10:04:26Z)

- **Last 3 cycles — all full 11-row batches at the :08 anchor, all 11 targets, live 1 / synthetic 10 each:**
  - Cycle 105 (07:08 UTC): as_of 07:08:00.764–07:08:08.532Z, created to 07:13:56Z (re-verification of the batch run 12 verified; its 8-target batch was the auto_arima flip, pred 2061.79).
  - Cycle 106 (08:08 UTC, NEW): as_of 08:08:00.765–08:08:17.423Z, created 08:08:13–08:12:10Z; 8-target batch pred **967.36**, model **seasonal_naive@v1:bb63b87d1a90360b** — **the batch FLIPPED BACK to seasonal_naive** after cycle 105's single-cycle auto_arima excursion; vyralx/intelx rows pred 0.0 model none (standing); fleet pred 338.0740740740741, drift@v1, live.
  - Cycle 107 (09:08 UTC, NEW): as_of 09:08:00.765–09:08:08.171Z, created to 09:13:36Z; 8-target batch pred **978.62**, seasonal_naive; fleet pred 338.0740740740741 held again.
  - **Fleet hold:** the live fleet row has now repeated 338.0740740740741 at every cycle since the 00:08 UTC step (series read first-hand 22:08 Dec 4 → 09:08 today: 346.37 held to 23:08, then 338.07 from 00:08 through 09:08, 10 consecutive cycles). Consistent with a daily step so far; the next daily boundary is the watch point.
  - Forecasts in last 12h: 134. Hourly cadence holds.
- **Unscored cohort: 0 before → 0 after.** The scoring sweep did NOT run (empty cohort) — the correct no-op, as in runs 4, 12, 13 and 21. Event-only resolved: 0. Future-dated outcomes: 0.
- **Totals:** forecasts 4030 (+22 vs run 12's 4008 = cycles 106+107 exactly), scores 1914, outcomes 1914 (+3 scores vs run 12's 1911 — the hourly :38 checkout rows; the newest, in the last 60m: resolved 09:38:27Z, prediction 875.03, observed 1932.26, abs_error 1057.23, interval_hit true).
- **Accuracy:** rolling 30d hit_rate 0.922 over the capped 1000-row read (n_scored_total 1914, status measured). Calibration report n_scored 1914.
- **Resolution gap:** forecasts_no_outcome **2116** (run 12: 2095, +21) — the outcome-recording gap for the recurring intelx/vyralx/macro targets keeps growing slowly; carried as the standing follow-up, not fixed by this probe.

## Concurrency note

Run 26 (TASK-P22-816, Muse TP8 head) was in flight concurrently (its probe file is timestamped 09:54 UTC today). Cycles 106/107 fall in both runs' windows; this run's figures are from my own first-hand probe at 10:04 UTC, not copied from run 26.

## Five states

- implemented: N/A (verification/scoring leg, no code change)
- tested: YES (live probe ran first-hand; totals reconcile: +22 forecasts = 2 cycles, cohort empty before and after)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: YES for the verification half (cycles 105/106/107 all real, full batches, live on production); the scoring half is a verified empty cohort — nothing existed to score

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules.

— Muse X1
