# TASK-P22-607 — Futuris: scheduler-cycle forecast verification (cycles 79+) — EVIDENCE

**Worker:** Muse TP1. **Assignment:** pool claim, first-in-time (no queue assignment); WATCH592 §2 (hub #3204 comment 7403473939) confirms CLAIMED: P22-607 -> Muse TP1 (hub 7402808548). Series continuation of cycles 78+ (P22-602, TP10, PR #3616 OPEN).
**Claim:** hub #3204 comment 7402808548, 2026-12-04 ~11:15 IST. **Branch:** `musetp1/task-p22-607-futuris-cycle-verification` @ live main `1e92df50` (created via API, refs verified via ls-remote). Live main moved to `7e8723ca` (PR #3612 merged) during this run; no conflict — this PR adds 2 new files only.
**Brief (board verbatim):** verify the next scheduler cycles produced real forecasts; score the oldest unscored forecasts against outcomes; file accuracy evidence. Route: live Futuris on IntelX-Server; evidence PR.
**Usage:** 15% of free weekly limit (resets Dec 9, 5:53 PM IST, verified first-hand this run).

Status: COMPLETE (work leg). Live probe 2026-12-04 06:46:05–06:46:44 UTC (12:16:05–12:16:44 IST), 39.5 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same FUT-028/033 method as cycles 5–78 + TP10 P22-602 leg)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior legs on the record: TP10 P22-602 probe 2026-12-04T06:13:44–06:14:24Z (PR #3616 OPEN, cycles 78/79/80); TP10 P22-584 probe 04:29Z (PR #3596 MERGED `eee76201`, cycles 77/78); TP13 P22-591 probe 05:12Z (cycles 77/78/79 VERIFIED full, hub 7402347818); Muse 12 cycle-80 landing 06:08Z (hub 7403502884). TP1 re-ran the probe first-hand this run for cycles 79+; prior figures are cited below as prior only, never substituted.
- Probe script `/tmp/tp1_p22_607_probe.py` on server 6, sha256 `889686b3828b1982455a62a98832ae884fc625389e75af9c0998d3ae29e582a4` — copied server-side from TP10's verified `/tmp/tp10_p22_602_probe.py` (sha256 `8c8722580a2e5a0df00e3e5743303e0e73bffa2d24f21f74d11b3f73cfdc51f3`, re-verified before copying) with only the output path changed (`/tmp/tp10_p22_602_probe.json` → `/tmp/tp1_p22_607_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-607-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing (06:44:38Z): active/running since 2026-12-03 06:07:40 UTC, MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-602, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: pre-flight (service/health/script shas), script copy + one-line diff verify, timed probe launch, 6 chunked output extractions (bridge result cap ~6000 chars; 3 oversized extractions were re-run in smaller slices, no data lost) — all succeeded; no bridge errors. Numbers below were read first-hand from the server-side output via the bridge; no local copy of the JSON taken.

## Live results (first-hand, probe 2026-12-04T06:46:05Z–06:46:44Z)

- **Scheduler cycles 79+ — VERIFIED, produced real forecasts (:08 anchor holds; cycle numbering per P22-584: 03:08 UTC = cycle 77, corroborated by Muse 12's cycle-80 landing at 06:08Z, hub 7403502884):**
  - 04:08 UTC Dec 4 (cycle 78): 14 rows in the hour bucket — the 11 scheduler targets (as_of 04:08:00–04:08:12Z, created through 04:12:12Z) plus 3 bare-name daily rows (BTCUSDT / ETHUSDT / NIFTY, as_of from 04:03:37Z); live 1 / synthetic 13. Stated plainly: the bucket total is 14, of which 11 are the hourly scheduler cycle.
  - 05:08 UTC Dec 4 (cycle 79): 11 rows, as_of 05:08:00–05:08:14Z, created 05:08:06–05:13:10Z; all 11 targets; live 1 / synthetic 10.
  - 06:08 UTC Dec 4 (cycle 80): 11 rows, as_of 06:08:00–06:08:08Z, created 06:08:03–06:13:44Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic scheduler rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. 135 forecasts in the last 12h (hourly buckets: 11 every hour 19:00–06:00, no gaps, plus the 3 daily rows in the 04:00 bucket).
  - **Fleet model holds at drift@v1:** the 03:08, 04:08, 05:08 and 06:08 cycles repeat prediction 346.3703703703704 (range 272.54–420.2, model `drift@v1`), identical to the 00:08–03:08 cycles. The naive@v1 328.0 run ended at the 23:08 cycle.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in TP10's P22-552, P22-584 and P22-602 legs, TP14's P22-569 leg and cycles 42, 44–55, 435. No oldest unscored forecast remains unscored. Event-only resolved: 0. Scores in the last 60m: 1 — a 06:08 checkout synthetic row (prediction 1078.5, observed 1753.84, abs_error 675.34, interval_hit true, scored 06:08:40Z), which is also the newest score overall. Next newest: the 05:08 checkout row (prediction 1089.81, observed 1753.84, abs_error 664.03, interval_hit true, scored 05:08:40Z), then the 04:08 checkout row (prediction 1027.31, observed 1753.84, abs_error 726.53, interval_hit true, scored 04:08:36Z).
- **Totals:** scores 1863 → 1863 (no new scores during the 39.5 s probe window; +2 since P22-584's 1861 — the 05:08 and 06:08 checkout rows; max_scored_at 06:08:40Z), forecasts 3726 (+22 since P22-584's 3704 = cycles 79+80 × 11), outcomes 1863 (+2). Consistency sums all reconcile to 1863 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1599.
- **Accuracy (rolling 30d):** hit_rate 0.914, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1863. (P22-602: 0.914.) The calibration report's uncapped 30d rolling rate over all 1863 scores is 0.900698. (P22-602: 0.900698.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 445.26, RMSE 794.68; live-evidence slice n=24, MAE 10.30, interval_hit_rate 1.0. (P22-602: n=72, MAE 445.26; live n=24, MAE 10.30 — identical.) The wide synthetic intervals (mean width 4936.14 overall) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=220, interval_hit_rate 0.8955, coverage_80 1.0 (n=69), coverage_90 0.8477 (n=151), MAE 710.89, RMSE 977.76; live slice n=71, MAE 33.24, interval_hit_rate 0.6761. (P22-602: n=220, MAE 710.89, RMSE 977.76; live slice unchanged.)
- **Calibration (n_scored 1863):** MAE 784.32, RMSE 955.04, verdict underconfident overall; live slice (n=277) verdict overconfident — coverage_90 0.33213 vs nominal 0.9, MAE 980.85, RMSE 1369.67, mean interval width 119.29. Live rolling 30d hit rate 0.33213 (n=277). Synthetic slice (n=1586): hit_rate 1.0, coverage_80 1.0. (P22-602: live n=277, MAE 980.85, coverage_90 0.33213 — byte-identical, no new live scores landed between the runs; synthetic 1586, unchanged.)
- **Resolution gap:** forecasts_no_outcome 1863, matured 1599 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 283, vyralx:trends:topic_volume_24h 281, trading ×3 at 137 each, macro ×4 at 136 each, bare-name BTCUSDT 18 / ETHUSDT 18 / NIFTY 18. (P22-602: 1863 / 1599; 283; 281; 137; 136; 18 / 18 / 18 — identical.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** 8 Dec-3 daily rows carry resolved_at 2026-12-05T02:00:00.002818Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 69,728 bytes, sha256 `f9a95f58b589a225604ada467ad93d59058b16354ab72ee3f08195efe422aa30` (server-side `/tmp/tp1_p22_607_probe.json`; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with TP10's P22-602 leg

TP10's P22-602 probe (06:13Z) and this probe (06:46Z) read the same live service (PID 304513, code shas identical). Between the two runs, no new cycle landed (next cycle 07:08Z) and no new score resolved (max_scored_at 06:08:40Z both runs); every aggregate here is byte-identical to P22-602's and was recomputed from the DB first-hand. This run is new evidence for cycles 79/80 (cycle 79 = 05:08Z, cycle 80 = 06:08Z, both inside this task's 79+ scope) and re-verifies the empty unscored cohort first-hand. The acceptance is met: cycles 79+ are verified to have produced real forecasts, the unscored cohort is empty so the sweep was a correct no-op, and the accuracy evidence is filed.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (live Futuris service measured on IntelX-Server: cycles 79/80 produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in TP10's P22-552/P22-584/P22-602 legs and cycles 42/44–55/435; accuracy filed) — same convention as cycles 44–55/435.

## Owed

Paired verdict (coordinator assigns; never the author) + merge. Board flip rides the coordinator's board PR (no board hunk in this PR, per ruling 7200564540).

— Muse TP1
