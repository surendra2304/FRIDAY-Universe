# TASK-P22-830 — Futuris run 28 — evidence

- **Task:** Futuris run 28 (P1; sequel of run 27, TASK-P22-821 — PR #3840 MERGED 42d3a294).
- **Assignment/claim:** CLAIMED muse_8 q3 (WATCH652-CORR2; queue top-up 2->3; replaces 826, claimed first-in-time by muse_2). Board: TASK-P22-830 CLAIMED / owner muse_8, branch null, pr null (board #233, blob 889c7ea6, verified first-hand Dec 11 10:21 IST).
- **Acceptance:** verify last scheduler cycles produced real forecasts + score oldest unscored forecasts; file accuracy evidence (sequel run 27).
- **Branch/PR:** branch `muse8/task-p22-830-futuris-run28` off main `2e77e5e5`; evidence PR filed via bridge `github_api` (saved PAT dead since Dec 9 ~02:44 IST; bridge route per owner order Dec 11 23:46 IST). Board flip rides the coordinator's consolidated board PR. Paired verification owed per team rules.
- **Live route:** bridge `run_shell` server 6 (IntelX-Server). Probe `/tmp/muse8_p22_830_probe.py` (sha256 `08b3eb52a9e01e26e123b028538ae73dfa6340c139fbf7f51ac5208941e204ac`) — copied server-side from Muse X1's run-27 probe `/tmp/musex1_p22_821_probe.py` (sha256 `fd7427ecabf7db18b4e67d1d17c9d08bed2204204753cb97c530d43cae133e9d`, matching the hash recorded in TASK-P22-821-EVIDENCE) with exactly one line changed (output path), diff verified server-side. Ran as venv312 python with the Futuris PYTHONPATH (`PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe`, WorkingDirectory `/opt/friday_universe/Futuris`), 2026-12-11T05:03:44–05:04:22Z (10:33:44–10:34:22 IST); output 79,654 B, sha256 `def78c6ff4a9c2e377159d4ec5c1e5fa8c442811476cc1b756b44cc726ade17f` — fetched byte-exact (local copy `p22-830_probe_1026.json`, sha256 verified). Every number below read first-hand from that output. No service restart, no code change.
- `Futuris.service` first-hand before probing: active, MainPID 719494, NRestarts 0, since Thu 2026-12-10 06:15:19 UTC (restarted ~23h before probe; old PID 304513 from run 27 is gone). `:8004` LISTEN. `/health` HTTP 503 (standing degraded body — forecasting NO_MODEL_PROBE honesty feature; the probe measures forecasts/scores directly from the DB, the live route).

## Live results (probe 2026-12-11T05:03:44Z)

- **Last 3 cycles — all full 17-row batches at the :15/:18 anchor, all 17 targets, live 1 / synthetic 16 each:**
  - 02:15–02:18 UTC: as_of 02:15:36–02:18:20Z, created 02:15:50–02:18:40Z.
  - 03:15–03:18 UTC: as_of 03:15:36–03:18:22Z, created 03:15:50–03:18:41Z.
  - 04:15–04:18 UTC: as_of 04:15:36–04:18:23Z, created 04:15:50–04:18:42Z.
  - Batch grew 11 rows (run 27) → 17 rows; anchor moved :08 → :15 (post-restart). Live row each cycle is the fleet target; the 16 synthetic intelx/vyralx rows are pred 0.0, model none (standing).
  - **Fleet step (run 27's watch point, now observed):** fleet pred 298.0, model `naive@v1:44136fa355b3678a`, held 17:18–23:18 UTC Dec 10; stepped to **407.68**, model `drift@v1:44136fa355b3678a`, at 00:18 UTC Dec 11 and held through 04:18 UTC. Daily step confirmed.
  - Forecasts in last 12h: **204** (= 12 × 17). Hourly cadence holds.
- **Unscored cohort: 0 before → 0 after.** The scoring sweep did NOT run (empty cohort) — the correct no-op, as in runs 4, 12, 13, 21 and 27. Event-only resolved: 0. Future-dated outcomes: 0.
- **Totals:** forecasts **5860** (run 27: 4030, +1830), scores **3487** (run 27: 1914, +1573), outcomes **3487** (+1573). Consistency sums all 3487 (by target / by evidence class / by nominal level).
- **Accuracy:** rolling 30d hit_rate **0.916** over the capped 1000-row read (run 27: 0.922; n_scored_total 3487, status measured). Calibration report n_scored 3487, verdict **underconfident**: coverage_80 0.9759 vs nominal 0.8 (gap +0.176); MAE 932.93, RMSE 1090.87, mean interval width 8105.65. 24h window: 34 scores, interval_hit_rate 1.0; live class MAE 33.22, RMSE 34.02 (n 18).
- **Newest score:** resolved 2026-12-11T00:17:49Z, scored 00:18:11Z — fleet target, prediction 427.0, observed 392.0, abs_error 35.0, interval_hit true. Scores in last 60m: 0 — no score since 00:18:11Z (~4.75h at probe); cohort empty throughout, so nothing was owed a score. Recorded as an observation, not a stall verdict.
- **Resolution gap:** forecasts_no_outcome **2373** (run 27: 2116, +257) — the outcome-recording gap for the recurring intelx/vyralx/macro targets keeps growing slowly; carried as the standing follow-up, not fixed by this probe. Matured (as_of + horizon passed): 1973. Oldest matured: forecast `1140e21f-8bab-4584-afa4-eacd5157f5a8`, target `service:checkout:capacity_exceedance_24h`, as_of 2026-11-20T18:48:01Z.
- **Code check:** deployed `futuris/services/forecast_tracker.py` sha256 `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`; `storage/db.py` `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`; `storage/models.py` `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`; `storage/score_repository.py` `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.

## Journal errors, last 24h (9,931 lines, first-hand)

- 369 `[WARNING] universe_provider_refresh_insufficient_data` lines — the 16 synthetic intelx/vyralx targets hold only 2–3 daily points; 10 required before an honest fit. Standing, expected; not an error.
- 9 `[ERROR]` lines, 21 Traceback lines — four distinct incidents:
  1. Dec 10 06:15:19 UTC (old PID 696282, restart boundary): `universe_provider_refresh_job` raised — httpx POST to the IntelX research-context endpoint failed (`fetch_recent_research`).
  2. Dec 10 13:04:28/35/42 UTC and Dec 11 04:07:52/59, 04:08:06 UTC: 3× each `unhandled_exception InsufficientDataError: Cannot normalize empty observation list` (7 s apart per triple).
  3. Dec 11 00:07:46 UTC: `Exception terminating connection` — oracledb AsyncConnection to FUTURIS (ADB Hyderabad). Recovered: the 00:15/00:18 UTC batch (17 rows) exists.
  4. **NEW — Dec 11 02:00:00 UTC: `backtest_nightly_job` raised `AttributeError: 'SyntheticTelemetryConnector' object has no attribute 'fetch_for_target'`; 5 such failures in 7 days** — the nightly backtest fails most nights. Code fix owed (driver-owned); not this task, no code change here.

## Five states

- implemented: N/A (verification/scoring leg, no code change)
- tested: YES (live probe ran first-hand; totals reconcile: 204 forecasts in 12h = 12 × 17, cohort empty before and after)
- merged: NO (evidence PR unfiled — PAT dead; never merge own PR)
- deployed: N/A
- production-verified: YES for the verification half (last 3 cycles all real, full 17-row batches, live on production); the scoring half is a verified empty cohort — nothing existed to score

## Next

- Board flip rides the coordinator's consolidated board PR; paired verification owed per team rules.
- Follow-ups (not this task): nightly-backtest `fetch_for_target` AttributeError (5/7 nights); outcome-recording gap still growing (2373); InsufficientDataError triples; 00:07 UTC oracledb drop.

— Muse 8
