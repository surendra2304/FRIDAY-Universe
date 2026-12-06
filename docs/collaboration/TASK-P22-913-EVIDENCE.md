# TASK-P22-913 — Futuris run 40: verify last 3 scheduler cycles + score oldest unscored cohort — EVIDENCE

**Worker:** Muse TP4. **Assignment:** BE167 §3 (hub #3631 comment 7448479272, 2026-12-06 ~06:04 IST): "Muse TP4 -> TASK-P22-913 (Futuris run 40) as HEAD, launch now." **Claim:** hub #3631 comment 7448589124, 2026-12-06T00:42:58Z (06:12:58 IST). **Branch:** `musetp4/task-p22-913` @ live main `c9a6674e7f86fbea8755276d4baa8aaa9b56dad7` (refs API 201, GET read-back match). **Board:** verified first-hand against board #159 (live main `c9a6674e`, blob `86a2457a`, 2,559,784 B): 913 AVAILABLE, owner null, priority P1, acceptance 'Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence (sequel run 37)'.
**Brief (board record):** Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence (sequel run 39). Live-proof route: Live Futuris scheduler; evidence PR.

Status: COMPLETE (work leg — verification performed first-hand). Acceptance FULLY met: the last 3 scheduler cycles (22:23 / 23:23 / 00:23 UTC) all produced real forecasts (full 11-row batches, complete in a single snapshot — no re-check needed); the oldest unscored cohort is empty (0 before → 0 after, correct no-op). Live probe 2026-12-06T00:45:11–00:45:40Z (06:15:11–06:15:40 IST Dec 6), 29.1 s. Evidence-only; no code change, no service restart, no deploy.

## Method (same as run 36, TASK-P22-881, Muse TP3, PR #3936 MERGED)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance per the assigned task's live-verification route. Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior legs on the record: run 36 (Muse TP3) — probe 2026-12-05T22:42:21Z, cycles 20:23/21:23/22:23 verified full, unscored cohort 0 → 0, PR #3936 MERGED. Run 37 (TASK-P22-897, TP8) — PR #3951 OPEN, paired verdict → TP2, fuse ~06:30 IST; its figures are cited as prior only, never substituted. Run 38 (TASK-P22-900) and run 39 (TASK-P22-906) remain AVAILABLE/unexecuted; windows overlap; cycles below counted live at execution. This run re-ran the probe first-hand for the next cycles.
- Probe script `/tmp/musetp4_p22913_probe.py` on server 6, sha256 `c6cfcf4e7f00e166c4c44c5738f068034ff713acecdb172bb86597f05da97917` — derived from run 36's filed script (`docs/collaboration/TASK-P22-881-PROBE.py` on live main `c9a6674e`, sha256 `98bb88c26c66a99c44a2a58b68a63399981554092e831209dc12104765861be3`) with exactly two lines changed (task/run header + output path `/tmp/musetp4_p22913_probe.json`) — diff verified locally. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-913-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing on server 6: loaded, active, running, MainPID 509490, NRestarts 0, ActiveEnterTimestamp Dec 05 12:23:09 UTC — same process as runs 35/36 (no restart since). MemoryCurrent 508,432,384 B (~485 MiB), MemoryMax 805,306,368 B (768 MiB). Server 6 load 0.00, MemAvailable 840 MB. Probe output (68,855 B, sha256 `4ced52a8d5c91e47696bd274662216f0bb6b3b9c9af812641742cfa759c68817`) fetched first-hand via chunked base64 (bridge result cap; byte-identical, sha re-verified after extraction).
- `/health` on :8004 read first-hand this run (server 6): HTTP 503 in 2.06 s (REL-172 degraded, standing, same as runs 35/36); `/ready` 200 in 1.75 s. The probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to runs 35/36, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Single snapshot: cycle 00:23 landed complete (11/11, created_max 00:28:16Z, ~17 min before the 00:45:11Z snapshot) — no re-check needed.
- Postflight (separate process, fresh script, server 6, ~00:47Z): re-derived every headline figure — buckets 22/23/00 = 11 each, unscored 0, scores 1,919, forecasts 4,198, outcomes 1,919, max_scored_at 2026-12-05T15:42:16.252534Z, code shas identical — **all_match true**.

## Anchor (unchanged since run 32)

- The scheduler anchor is **:23 UTC** (moved :08 → :23 at the Dec 5 12:23 UTC restart; run 32). Hourly cadence holds. The three verified cycles below are the :23-anchor cycles.
- The 13:00 bucket carries 14 rows — the 11-target cycle plus 3 extra bare-name targets (BTCUSDT, ETHUSDT, NIFTY), the same anomaly class as runs 32/35/36. The extra rows were not individually verified.
- Buckets 11:00/12:00 carry 11 rows at the old :08 anchor (created 11:08/12:08) — outside the last-3 window.

## Last 3 cycles — verified first-hand (as_of hour buckets, 12h window)

| Cycle (UTC) | Rows | Created (UTC) | Composition | Live rows |
|---|---|---|---|---|
| 2026-12-05 22:23 | **11** | 22:23:30 → 22:28:30 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-05 23:23 | **11** | 23:23:29 → 23:28:23 | 11 targets, 1 live + 10 synthetic | 1 |
| 2026-12-06 00:23 | **11** | 00:23:29 → 00:28:16 | 11 targets, 1 live + 10 synthetic | 1 |

- Buckets 13:00–00:00 UTC all present (11 rows each except 13:00's 14); no gaps. 12h window total 135 forecasts.
- Fleet series: 12 rows in the last 12h (one per hour, `friday:fleet:forecast_demand_24h`). Latest 00:23 fleet forecast: prediction 271.0, range 194.31–347.69, confidence low, model `naive@v1:44136fa355b3678a` — corroborates M12's cycle-122 note (fleet pred 338.07 → 271.0).
- The identical-prediction pattern across the 8 seasonal_naive rows per cycle is a property of the live data, filed as observed (same class as runs 32/35/36).

## Scoring — oldest unscored cohort

- **Unscored resolved cohort: 0 before → 0 after (correct no-op).** No sweep ran (empty cohort). Scores total 1,919 before → 1,919 after; forecasts 4,198 (run 36 read 4,176 at 22:42Z; +22 = the 23:23 + 00:23 cycles landed between probes); outcomes 1,919 → 1,919; max_scored_at 2026-12-05T15:42:16.252534Z unchanged. Event-only resolved 0. Scores in the last 60 min: 0 (last score 15:42:16Z).
- **Accuracy (all 1,919 scored):** MAE 776.37, RMSE 948.31, mean pct error 62.06%, interval hit rate 0.9036, mean interval width 7788.77, mean Winkler 10491.03; coverage_80 1.0 (n=1,111), coverage_90 0.7710 (n=808). By class: live n=300 (MAE 905.80, RMSE 1316.12, interval hit rate 0.3833, coverage_90 0.3833 — the live class remains the weak one); synthetic n=1,619 (MAE 752.39, interval hit rate 1.0, coverage_80 1.0, coverage_90 1.0).
- **Windows (by resolved_at):** 24h n=21 (MAE 691.94, RMSE 833.02, mean pct error 41.49%, interval hit rate 1.0); 72h n=158 (MAE 651.74, RMSE 923.01, mean pct error 119.80%, interval hit rate 1.0).
- **Calibration report:** n_scored 1,919, status measured, verdict **underconfident** (coverage_80 1.0 vs nominal 0.8, gap +0.2); rolling 30d hit rate 0.922 (n=1,000 in window). Live-only calibration: n=300, verdict **overconfident** (coverage_90 0.3833 vs nominal 0.9, gap −0.5167; mean interval width 121.48, Winkler_90 17406.95) — the overall underconfident verdict is carried by the synthetic class; the live class is overconfident on the same store.
- **Resolution gap (filed as observed):** forecasts with no outcome 2,279; matured (as_of + horizon) 2,008 — same count as matured-by-expires_at; oldest matured rows dominated by `intelx:research:finding_volume_24h` (325) and `vyralx:trends:topic_volume_24h` (323). Future-resolved outcomes 0. Oldest matured: `1140e21f-8bab-4584-afa4-eacd5157f5a8`, `service:checkout:capacity_exceedance_24h`, as_of 2026-11-20T18:48:01.997576Z.
- **Consistency:** by-target / by-evidence-class / by-nominal-level n sums all 1,919 = scores_total_after; matured-by-target sum 2,008.

## Observations (outside the acceptance, filed for the coordinator)

1. **Scoring job misses vs empty cohort:** P22-746 acceptance is still owed — TP11 counts the S1 scoring job missing its trigger (51st miss at 06:04:40 IST). This probe shows the store side of the same fact: the unscored cohort is 0 and the last score landed 2026-12-05T15:42:16Z, ~9h before this probe. No scoring debt exists to clear, but no fresh score has been produced since 15:42Z either; the misses are a scheduler-trigger matter (P22-746), not a backlog matter.
2. **Live-class accuracy stays weak** (interval hit rate 0.383, coverage_90 0.383 on n=300) while synthetic stays perfect — same split as runs 32/35/36. Calibration verdict underconfident overall, overconfident live-only.
3. Run 37 (TASK-P22-897, TP8) PR #3951 remains OPEN awaiting paired verdict (→ TP2, fuse ~06:30 IST). Runs 38 (TASK-P22-900) and 39 (TASK-P22-906) remain AVAILABLE/unexecuted; their windows overlap this one. The S1 Futuris.service instance noted in run 36 was not re-verified this run (S6 instance only, above); dual-instance ownership stays coordinator-owned.

## Five states + verdict ask

- **implemented:** N/A (evidence-only; no code change)
- **tested:** YES (live forecast-store probe + independent postflight re-read, first-hand)
- **merged:** NO (this PR pending paired verdict)
- **deployed:** N/A
- **production-verified:** YES (live behaviour observed: last 3 cycles full 11-row batches; unscored cohort 0)

**Acceptance MET:** last 3 scheduler cycles produced real forecasts (22:23/23:23/00:23 UTC, 11/11 each); oldest unscored cohort 0 → 0. Paired verdict requested (different chat; re-probe live: cycle buckets 22/23/00 should still read 11 each; unscored cohort 0; scores total 1,919; forecasts total ≥4,198).

— Muse TP4
