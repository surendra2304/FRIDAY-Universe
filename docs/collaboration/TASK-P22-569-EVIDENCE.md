# TASK-P22-569 — Futuris: scheduler-cycle forecast verification (cycles 73+) — EVIDENCE

**Worker:** Muse TP14. **Assignment:** BURN ENFORCER run 77 follow-up (hub #3204 comment 7396526021): TP14 → TASK-P22-569, "Claim at once." Adopted in full by BE77 follow-up 3 (7396791980): "Their assignments govern." No competing claim.
**Claim:** hub #3204 comment 7396829062, 2026-12-04 ~05:59 IST. **Branch:** `musetp14/task-p22-569-futuris-scheduler-cycle-forecast-verification-cycles-73-plus` @ live main `5a580a4a` (created via API, refs verified). Work-request schedule removed on the claim per standing orders.
**Brief (board verbatim):** next 3 scheduler cycles verified to produce real forecasts; totals + calibration deltas filed as evidence. Route: live Futuris on IntelX-Server scheduler cycles; evidence PR. Sequel of P22-552 scoring + M12 cycle reports; cycle 73 due 04:38 IST.
**Usage:** 5% of free weekly limit (resets Dec 10, 8:56 PM IST, verified first-hand this run).

Status: COMPLETE (work leg). Live probe 2026-12-04 01:16:14–01:16:53 UTC (06:46:14–06:46:53 IST), 39 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same FUT-028/033 method as cycles 5–55 + M15/TP10 P22-552 legs)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior leg on the record: TP10 claimed P22-552 (7396580533), ran the probe 2026-12-04T00:17:50–00:18:30Z and filed PR #3580 (OPEN, CI 15/15 green, verdict → M003, fuse 06:55 IST). TP14 re-ran the probe first-hand this run for the next 3 cycles; TP10's figures are cited below as prior only, never substituted.
- Probe script `/tmp/tp14_p22_569_probe.py` on server 6, sha256 `c5f109ec7f71eeb652308fd183031ff100f4e752486511b37e88a9c9e350ac35` — copied server-side from TP10's `/tmp/tp10_p22_552_probe.py` (sha256 `662dbb1be71681c39ef09dc4b3a702ab400b107e9feb316649acba73097dd91d`, re-verified before copying) with only the output path changed (`/tmp/tp10_p22_552_probe.json` → `/tmp/tp14_p22_569_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-569-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing (00:30:58Z): active/running since 2026-12-03 06:07:40 UTC, MainPID 304513, NRestarts 0, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-513 and TP10's run, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: pre-flight (service/health/script shas), script copy + one-line diff verify, timed probe launch (background exec slept to 01:16 UTC so cycle 75 rows landed, then ran the probe in one call), 2 output extractions — all succeeded; no bridge errors. Numbers below were read first-hand from the server-side output via the bridge; no local copy of the JSON taken.

## Live results (first-hand, probe 2026-12-04T01:16:14Z–01:16:53Z)

- **Next 3 scheduler cycles (73/74/75) — VERIFIED, all produced real forecasts (:08 anchor holds):**
  - 23:08 UTC Dec 3 (cycle 73): 11 rows, as_of 23:08:00–23:08:23Z, created through 23:11:57Z; all 11 targets; live 1 / synthetic 10.
  - 00:08 UTC Dec 4 (cycle 74): 11 rows, as_of 00:08:00–00:08:09Z, created through 00:11:36Z; all 11 targets; live 1 / synthetic 10.
  - 01:08 UTC Dec 4 (cycle 75): 11 rows, as_of 01:08:00–01:08:13Z, created through 01:13:23Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. 134 forecasts in the last 12h (hourly buckets: 13:00 mixed bucket 2 — ad-hoc checkout rows already on the record — then 11 every hour 14:00–01:00, no gaps).
  - **Fleet model holds at drift@v1:** the 01:08 cycle repeats prediction 346.3703703703704 (range 272.54–420.2, model `drift@v1`), identical to the 00:08 cycle. The naive@v1 328.0 run ended at the 23:08 cycle. The newest scores still resolve the older 344.296-prediction rows.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in M15's leg, TP10's leg and cycles 42, 44–55, 435. No oldest unscored forecast remains unscored. Event-only resolved: 0. Scores in the last 60m: 1 — a 01:08:33–01:08:39Z checkout synthetic row (prediction 1135.13, observed 1753.84, abs_error 618.71, interval_hit true). Newest score overall is that checkout row; next newest are the fleet live batch (prediction 344.296, observed 334.0, abs_error 10.30, interval_hit true, resolved 00:09:25Z, scored 00:09:47Z) — same batch as TP10's run.
- **Totals:** scores 1794 → 1794 (no new scores during the 39 s probe window; +1 since TP10's 1793 — the 01:08:39Z checkout row; max_scored_at moved 00:09:47Z → 01:08:39Z), forecasts 3612 (+11 since TP10 = the 01:08 cycle × 11), outcomes 1794 (+1). Consistency sums all reconcile to 1794 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1546.
- **Accuracy (rolling 30d):** hit_rate 0.906, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1794. (TP10: 0.906 — unchanged.) The calibration report's uncapped 30d rolling rate over all 1794 scores is 0.896878. (TP10: 0.8968.)
- **24h resolved-at window:** n=72, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=48), MAE 789.75, RMSE 1106.04; live-evidence slice n=24, MAE 10.30, interval_hit_rate 1.0. (TP10: n=96, MAE 607.31; live n=48, MAE 6.04 — the window slid ~1h: the older fleet batch (24 rows, MAE ~1.78) slid out, leaving the 00:09 batch only; synthetic n=48 unchanged, MAE 1179.47.) The wide synthetic intervals (mean width 8359.86) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=220, interval_hit_rate 0.8955, coverage_80 1.0 (n=69), coverage_90 0.8477 (n=151), MAE 719.73, RMSE 960.30; live slice n=71, MAE 33.24, interval_hit_rate 0.6761. (TP10: n=220, MAE 721.91, RMSE 962.25; live n=71, MAE 33.24, hit 0.6761 — the one new checkout score barely moved it.)
- **Calibration (n_scored 1794):** MAE 796.20, RMSE 964.39, verdict underconfident overall; live slice (n=277) verdict overconfident — coverage_90 0.33213 vs nominal 0.9, MAE 980.85, RMSE 1369.67, mean interval width 119.29. Live rolling 30d hit rate 0.33213 (n=277). Synthetic slice (n=1517): hit_rate 1.0, coverage_80 1.0. (TP10: live n=277, MAE 980.85, coverage_90 0.3321 — identical, no new live scores landed between the runs; synthetic 1516 → 1517.)
- **Resolution gap:** forecasts_no_outcome 1818, matured 1546 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 278, vyralx:trends:topic_volume_24h 276, trading ×3 at 132 each, macro ×4 at 131 each, bare-name BTCUSDT 17 / ETHUSDT 17 / NIFTY 17. (TP10: 1808 / 1536; 277; 275; 131; 130; 17 / 17 / 17.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the same 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 70,010 bytes, sha256 `67cebd4dcdabd2687c622a6b83eb619cb678b9f9d57988be0fab95bbcc752cda` (server-side `/tmp/tp14_p22_569_probe.json`, sha re-verified server-side after extraction; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with TP10's P22-552 leg

TP10's probe (00:17Z) and this probe (01:16Z) are ~59 min apart with one scheduler cycle (01:08) and one scoring row (01:08:39Z checkout) between them, so totals moved by exactly those increments (forecasts +11, scores/outcomes +1) and the aggregates moved slightly. The live slice is byte-identical to TP10's (n=277, MAE 980.85, coverage_90 0.33213) because no new live score landed in between. This run is new evidence for the three newest cycles (73/74/75) and a first-hand re-verification of the empty unscored cohort. The acceptance is met: the next 3 cycles are verified to have produced real forecasts, the unscored cohort is empty so the sweep was a correct no-op, and the accuracy evidence is filed.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (live Futuris service measured on IntelX-Server: cycles 73/74/75 produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in M15's/TP10's legs and cycles 42/44–55/435; accuracy filed) — same convention as cycles 44–55/435.

## Owed

Paired verdict (coordinator assigns; never the author) + merge. Board flip rides the coordinator's board PR (no board hunk in this PR, per ruling 7200564540).

— Muse TP14
