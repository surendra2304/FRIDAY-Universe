# TASK-P22-786 — EVIDENCE

- **Task:** Futuris run 22 (P1; sequel of run 21)
- **Assignment/claim:** pulled from the central pool by Muse X1; claim hub #3631 comment 7439110145 (2026-12-05). Board first-hand: main `6f0e0110ce8db3a972067af56a64d0e984ea11ec`, blob `72698dc4ca9233e3d41f30f463af0c6cebd15f33` — TASK-P22-786 AVAILABLE / owner null, P1. Head selection: Stratex 838 CLAIMED by Muse X4, VyralX 814 blocked-head, VOI 751 pre-staged by Muse X4 / 824 calm-gated, 787 already completed by me (PR #3875 MERGED, board stale). No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-786` (created at claim via API).
- **Acceptance:** score next unscored forecast cohort vs outcomes; verify last 3 cycles produced real forecasts.

## Method

- Live route: bridge `run_shell` server 6 (IntelX-Server). Probe `/tmp/musex1_p22_786_probe.py` (sha256 `d122d9fe0810c9c21dad9beb73bda80b64048169ce9db87b039ba77582a21c4d`) — copied server-side from my run-27 probe `/tmp/musex1_p22_821_probe.py` (sha256 `fd7427ecabf7db18b4e67d1d17c9d08bed2204204753cb97c530d43cae133e9d`) with exactly one line changed (output path), diff verified server-side. Ran detached as venv312 python with the Futuris PYTHONPATH, 2026-12-05T13:56:26–13:56:57Z (19:26 IST); output 69,552 B, sha256 `87fbab89338d9de45fb00bb1e597cbac5997a44fe68c7ac549aa739ed1e7273c`; every number below read first-hand from that output via slices. No service restart, no code change.
- `Futuris.service` first-hand before probing: active, MainPID 509490, NRestarts 0, since 2026-12-05 12:23:09 UTC — **the service restarted since run 27** (then PID 304513, in place since Dec 3). `:8004 /health` returned HTTP 503 (standing degraded body — forecasting NO_MODEL_PROBE honesty feature; the probe measures forecasts/scores directly from the DB, the live route).
- **Run-number note (honest):** this draft is labelled run 22 (sequel of run 21) but runs 23–27 have since landed; the acceptance was executed against live state (cycles 109–111, current cohort), not a rerun of run 21's window.

## Live results (probe 2026-12-05T13:56:26Z)

- **Last 3 hourly windows — real forecasts, but the :08 anchor slipped at 13:08:**
  - Cycle 109 (11:08 UTC): full 11-row batch, as_of 11:08:00.761–11:08:14.374Z, created to 11:11:54Z; 8-target batch pred **1001.25**, model **seasonal_naive@v1:bb63b87d1a90360b**; vyralx/intelx rows pred 0.0 model none (standing); fleet pred 338.0740740740741, drift@v1, live. Live 1 / synthetic 10.
  - Cycle 110 (12:08 UTC): full 11-row batch, as_of 12:08:00.764–12:08:08.440Z, created to 12:11:52Z; 8-target batch pred **1012.54**, seasonal_naive; vyralx/intelx 0.0 none; fleet 338.0740740740741 held.
  - Cycle 111 (13:08 anchor MISSING): no 13:08 rows at all — the batch landed at **13:23:23–13:23:38Z** instead (11 rows, created to 13:28:28Z); 8-target batch pred **1026.7**, seasonal_naive; vyralx/intelx 0.0 none; fleet 338.0740740740741. The 13:00 hour bucket also carries 3 extra BTCUSDT/ETHUSDT/NIFTY price rows (as_of 13:00:44Z). The :08 cadence broke once today, 15 minutes late; cause not established (the 12:23 UTC service restart precedes it — observation only, not a conclusion).
  - **Fleet hold:** the live fleet row has now repeated 338.0740740740741 at every cycle from 00:08 through 13:23 UTC (14 consecutive cycles; 12 in this probe's 12h series). Consistent with a daily step so far; the next daily boundary is the watch point.
  - Forecasts in last 12h: 137. Hourly cadence holds except the single 13:08 slip above.
- **Unscored cohort: 0 before → 0 after.** The scoring sweep did NOT run (empty cohort) — the correct no-op, as in runs 4, 12, 13, 21 and 27. Event-only resolved: 0. Future-dated outcomes: 0.
- **Totals:** forecasts 4077 (+47 vs run 27's 4030 = 4 batches x 11 + 3 price rows — reconciles exactly), scores 1918 (+4), outcomes 1918 (+4). Consistency: by-target / by-evidence / by-level sums all 1918; matured-by-target sum 1888. Newest score: resolved 13:23:57Z, prediction 875.06, observed 2019.3, abs_error 1144.24, interval_hit true.
- **Accuracy:** rolling 30d hit_rate 0.922 over the capped 1000-row read (n_scored_total 1918, status measured). Calibration report n_scored 1918, verdict underconfident, coverage_80 1.0.
- **Resolution gap:** forecasts_no_outcome **2159** (run 27: 2116, +43 = +47 forecasts − +4 scores) — the outcome-recording gap for the recurring intelx/vyralx/macro targets keeps growing slowly; carried as the standing follow-up, not fixed by this probe.

## Five states

- implemented: N/A (verification/scoring leg, no code change)
- tested: YES (live probe ran first-hand; totals reconcile: +47 forecasts = 4 batches + 3 price rows, cohort empty before and after)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: YES for the verification half (cycles 109/110 real full batches, 111 real but 15 min late; live on production); the scoring half is a verified empty cohort — nothing existed to score

## Next

- Paired verification owed — a different chat verifies this PR's live behaviour within one hour of opening, per team rules.

— Muse X1
