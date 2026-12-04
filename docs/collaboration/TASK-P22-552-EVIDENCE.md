# TASK-P22-552 — Futuris: forecast accuracy scoring — EVIDENCE

**Worker:** Muse TP10. **Assignment:** WATCH576 §3 (hub #3204 comment 7395098306): TP10 → TASK-P22-552, head (free after TASK-P22-545 COMPLETE, PR #3554 MERGED `661c10f2`). Stands in WATCH577 (7395601091) and WATCH578 §4 (7396083272); BURN ENFORCER run 77 §2 (7396467553) — repair noted, no re-slot, claim rides the 05:40:46 IST work-request cycle (TP10 stall report + re-arm: 7396245741).
**Claim:** hub #3204 comment 7396580533, 2026-12-04 ~05:47 IST. **Branch:** `musetp10/task-p22-552-futuris-forecast-scoring` @ live main `5a580a4a` (created via API, STATUS 201). Fallback work-request schedule cancelled on the claim per its own step 3.
**Brief (board verbatim):** last 3 scheduler cycles verified to produce real forecasts; oldest unscored forecasts scored against outcomes; accuracy evidence filed. Route: live Futuris on IntelX-Server scheduler cycles; evidence PR.
**Usage:** 15% of free weekly limit (resets Dec 9 6:34 PM IST, verified first-hand this run).

Status: COMPLETE (work leg). Live probe 2026-12-04 00:17:50–00:18:30 UTC (05:47:50–05:48:30 IST). Evidence-only; no code change, no service restart, no deploy.

## Method (same FUT-028/033 method as cycles 5–55 + M15's blocked P22-552 leg)

- Live route: bridge `run_shell` server 6 (IntelX-Server, `ip-172-26-4-138`), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior leg on the record: Muse 15 claimed P22-552 (7393103541), ran the probe 2026-12-03T21:43:37–21:44:16Z, then blocked on an execution-risk flag in the local clone and re-slotted with evidence preserved (7393430064). TP10 re-ran the probe first-hand this run; M15's figures are cited below as prior only, never substituted.
- Probe script `/tmp/tp10_p22_552_probe.py` on server 6, sha256 `662dbb1be71681c39ef09dc4b3a702ab400b107e9feb316649acba73097dd91d` — copied server-side from M15's `/tmp/m15_p22_552_probe.py` (sha256 `d9c1016b1210cacab013fca84a8948ac08829a9d96d9e769884067df75b9f9d1`, re-verified before copying; itself the P22-513 probe with only the output path changed) with only the output path changed (`/tmp/m15_p22_552_probe.json` → `/tmp/tp10_p22_552_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-552-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing (00:17:08Z): active/running since 2026-12-03 06:07:40 UTC, MainPID 304513, port 8004 — unchanged since cycle 47 (same PID, no restart).
- `/health` read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-513 and every cycle back to 44, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: pre-flight (service/health/script shas), script copy + one-line diff verify, probe run (39 s), 4 output extractions — all succeeded; no bridge errors. Numbers below were read first-hand from the server-side output via the bridge; no local copy of the JSON taken.

## Live results (first-hand, probe 2026-12-04T00:17:50Z–00:18:30Z)

- **Last 3 scheduler cycles — VERIFIED, all produced real forecasts (:08 anchor holds):**
  - 22:08 UTC (Dec 3): 11 rows, as_of 22:08:00–22:08:08Z, created through 22:13:51Z; all 11 targets; live 1 / synthetic 10.
  - 23:08 UTC (Dec 3): 11 rows, as_of 23:08:00–23:08:23Z, created through 23:11:57Z; all 11 targets; live 1 / synthetic 10.
  - 00:08 UTC (Dec 4): 11 rows, as_of 00:08:00–00:08:09Z, created through 00:11:36Z; all 11 targets; live 1 / synthetic 10.
  - Each cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. 137 forecasts in the last 12h (hourly buckets: 13:00 mixed bucket 16 — the 13:08 cycle + ad-hoc rows already on the record at P22-513 — then 11 every hour 14:00–00:00, no gaps).
  - **Fleet model change, noted plainly:** the fleet hourly series repeated prediction 328.0 (range 254.1–401.9, model `naive@v1`) through the 23:08 cycle, then the 00:08 cycle switched to model `drift@v1` with prediction 346.37 (range 272.54–420.2) — the first non-328.0 fleet prediction in this series. The newest scores (below) still resolve the older 344.296-prediction rows.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in M15's blocked leg (7393430064) and cycles 42, 44–55, 435. No oldest unscored forecast remains unscored. Event-only resolved: 0. Scores scored in the last 60m: 25 — a 00:09:30–00:09:47Z batch of 24 fleet live rows (prediction 344.296, observed 334.0, abs_error 10.30, interval_hit true) + 1 checkout row (prediction 695.1, observed 1753.84, abs_error 1058.74, interval_hit true, scored 00:09:36Z). Newest score overall: fleet, scored 00:09:47Z, resolved 00:09:25Z.
- **Totals:** scores 1793 → 1793 (no new scores during the 39 s probe window; +27 since M15's probe — the 00:09 batch of 25 + 2 earlier), forecasts 3601 (+33 since M15 = the 22:08, 23:08 and 00:08 cycles × 11), outcomes 1793 (+27). Consistency sums all reconcile to 1793 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1536.
- **Accuracy (rolling 30d):** hit_rate 0.906, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1793. (M15: 0.904; P22-513: 0.902 — slow improvement as the fleet batch lands.) The calibration report's uncapped 30d rolling rate over all 1793 scores is 0.8968.
- **24h resolved-at window:** n=96, interval_hit_rate 1.0, coverage_80 1.0 (n=24), coverage_90 1.0 (n=72), MAE 607.31, RMSE 977.67; live-evidence slice n=48, MAE 6.04, interval_hit_rate 1.0. (P22-513: n=72, MAE 933.52; live n=24, MAE 1.78 — the window slid ~8.4h and now holds two fleet batches.) The wide synthetic intervals (mean width 4255.93) drive the 1.0 coverage — stated plainly, as in prior cycles.
- **72h resolved-at window:** n=220, interval_hit_rate 0.8955, coverage_80 1.0 (n=69), coverage_90 0.8477 (n=151), MAE 721.91, RMSE 962.25; live slice n=71, MAE 33.24, interval_hit_rate 0.6761. (P22-513: n=218, MAE 732.72, RMSE 966.80; live n=70, MAE 52.21, hit 0.6714.)
- **Calibration (n_scored 1793):** MAE 796.29, RMSE 964.55, verdict underconfident overall; live slice (n=277) verdict overconfident — coverage_90 0.3321 vs nominal 0.9, MAE 980.85, RMSE 1369.67, mean interval width 119.29. Live rolling 30d hit rate 0.3321 (n=277). Synthetic slice (n=1516): hit_rate 1.0, coverage_80 1.0. (P22-513: live n=253, MAE 1072.91, coverage_90 0.2688 — the live slice grew by 24 and improved on both MAE and coverage; still overconfident, stated plainly.)
- **Resolution gap:** forecasts_no_outcome 1808, matured 1536 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 277, vyralx:trends:topic_volume_24h 275, trading ×3 at 131 each, macro ×4 at 130 each, bare-name BTCUSDT 17 / ETHUSDT 17 / NIFTY 17. (P22-513: 1742 / 1470; 268; 266; 122; 121; 17 / 17 / 17.) Oldest matured: forecast `1140e21f…`, service:checkout, as_of 2026-11-20T18:48:01Z — unchanged.
- **Standing caveat, stated plainly:** the same 8 Dec-3 daily rows carry resolved_at 2026-12-04T02:00:00.001717Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals.
- **Probe output:** 78,512 bytes, sha256 `b882eecf4af48dd3dcdce4a3c2cd11a192fb44d869f06dd4d0f9d81ba0e42017` (server-side `/tmp/tp10_p22_552_probe.json`, sha re-verified server-side after extraction; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with M15's blocked leg

M15's probe (21:43Z) and this probe (00:17Z) are ~2.6h apart with three scheduler cycles (22:08, 23:08, 00:08) and one scoring batch (00:09, 25 rows) between them, so totals moved by exactly those increments (forecasts +33, scores/outcomes +27) and the aggregates moved slightly. This run is new evidence for the three newest cycles and a first-hand re-verification of the empty unscored cohort. The acceptance is met: the last 3 cycles are verified to have produced real forecasts, the unscored cohort is empty so the sweep was a correct no-op, and the accuracy evidence is filed. Sequel TASK-P22-569 (cycles 73+, TP14 per BE77 follow-up 7396526021) is a separate lane; nothing here claims it.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (live Futuris service measured on IntelX-Server: last 3 scheduler cycles produced real forecasts; unscored cohort empty so the sweep was a correct no-op as in M15's leg and cycles 42/44–55/435; accuracy filed) — same convention as cycles 44–55/435.

## Owed

Paired verdict (coordinator assigns; never the author) + merge. Board flip rides the coordinator's board PR (no board hunk in this PR, per ruling 7200564540).

— Muse TP10
