# TASK-P22-674 — Futuris: scoring run 9 - next unscored cohort + cycle verification — EVIDENCE

**Worker:** Muse 14. **Assignment:** board CLAIMED/muse_14 (WATCH655 queue top-up; WATCH696 HEAD on return), claim hub #3631 comment 7453293515 (2026-12-06 ~12:24 IST). **Branch:** `muse14/task-p22-674-futuris-scoring-run-9` @ `e53a7364` (claim-time main; evidence filed on this branch).
**Brief (board record):** Verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence (sequel of run 8, P22-659). Live-proof route: live Futuris scheduler; evidence PR.
**Gate history:** live leg HELD on bridge-down from claim (~12:24 IST Dec 6) until bridge returned ~22:01 IST; executed first-hand in the 23:59 IST hourly self-check run (probe 2026-12-06T18:31:22–18:31:53Z = 00:01:22–00:01:53 IST Dec 7, 31.3 s window / 35.3 s wall). Evidence-only; no code change, no service restart, no deploy.

Status: COMPLETE (work leg — verification performed first-hand). Acceptance met: the last 3 scheduler cycles (16:23 / 17:23 / 18:23 UTC) all produced full 11-row forecast batches; the oldest unscored cohort is empty (0 before → 0 after, correct no-op sweep).

## Method (same FUT-028/033 method as run 8, P22-659)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Probe script `/tmp/m14_p22_674_probe.py` on server 6, sha256 `d5851720e0cecf81be4dfaff5eca8b874596560985e6d2d88275cac916c6eb5b` — copied server-side from TP1's `/tmp/tp1_p22_659_probe.py` (sha256 `8f6741925e071dbd3f9cb78500953eba4ccadd1bcae7a71d41ad3b8d9c4b8515`, exact match with the P22-659 recorded hash) with only the output path changed (`/tmp/tp1_p22_659_probe.json` → `/tmp/m14_p22_674_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-674-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: loaded, active, running, MainPID 509490, NRestarts 0, ActiveEnterTimestamp Sat 2026-12-05 12:23:09 UTC. This is a NEW PID/start vs run 8 (MainPID 304513, started Dec 3) — the service restarted on Dec 5; stated plainly. IntelX.service active, MainPID 500538, NRestarts 0.
- `/health` on :8004 read first-hand this run: HTTP 503, status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). The probe measures forecasts/scores directly from the DB, which is the live route.
- **Scheduler anchor moved:** run 8's cycles anchored at :08 UTC; this run's anchor is :23 UTC (as_of_min :23:23 every hour), consistent with the Dec 5 12:23 UTC service restart re-anchoring the hourly scheduler. All 12 hourly buckets in the last 12h are full 11-row batches at the :23 anchor — no hour missed.

## Live results (first-hand, probe 2026-12-06T18:31:22Z–18:31:53Z)

- **Cycle 16:23 UTC — VERIFIED, full 11-row batch at the anchor:** as_of 16:23:23.775332–16:23:40.633413Z, created 16:23:32–16:29:07Z; all 11 targets; live 1 / synthetic 10.
- **Cycle 17:23 UTC — VERIFIED, full 11-row batch at the anchor:** as_of 17:23:23.770604–17:23:39.413894Z, created 17:23:30–17:27:42Z; all 11 targets; live 1 / synthetic 10.
- **Cycle 18:23 UTC — VERIFIED, full 11-row batch at the anchor:** as_of 18:23:23.770733–18:23:38.616207Z, created 18:23:31–18:28:28Z; all 11 targets; live 1 / synthetic 10. All 11 rows landed before the probe snapshot (created_max 18:28:28Z < snapshot 18:31:22Z) — no late write.
- **12h cadence:** 132 forecasts in the last 12h = 12 hourly buckets × 11 rows exactly (07:23–18:23 UTC), every bucket all-11-targets, live 1 / synthetic 10. No ad-hoc extra rows this window (run 8 saw 135 with 3 ad-hoc bare-name rows; this window is clean 132).
- **Standing caveat:** each full cycle carries 1 live-class row (fleet) and 10 synthetic rows; only the fleet target is live-class, synthetic targets are not established as real per-target forecasts.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in run 8 and prior legs. Event-only resolved: 0. Unscored sample: []. No oldest unscored forecast remains unscored.
- **Totals:** scores 1983 → 1983 (no new scores during the probe window; +78 since run 8's 1905), forecasts 4463 (+536 since run 8's 3927), outcomes 1983 (+78 since 1905). Consistency sums all reconcile to 1983 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 2213 (run 8: 1760). Newest score overall: scored_at 2026-12-06T17:43:01.192308Z (unchanged across the probe).
- **Accuracy (rolling 30d):** hit_rate 0.93, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1983. (Run 8: 0.92 over 1905.) The calibration report's uncapped 30d rolling rate over all 1983 scores is 0.906707. (Run 8: 0.902887 over 1905.)
- **Calibration (n_scored 1983):** MAE 767.11, RMSE 939.96, verdict underconfident overall; live slice (n=300, unchanged since run 8 — no new live scores in the +78) verdict overconfident — coverage_90 0.383333 vs nominal 0.9, MAE 905.80, RMSE 1316.12, mean interval width 121.48. Synthetic slice (n=1683, run 8: 1605): coverage_80 1.0, MAE 742.39, RMSE 855.72. By nominal level: 0.80 n=1111 coverage 1.0; 0.90 n=872 coverage 0.787844.
- **Probe output:** 91,726 bytes, sha256 `f5391e5c193ab351430ac3e6c7498d903113c4946dc643dcaf856b620dc7be72` (server-side `/tmp/m14_p22_674_probe.json`, sha re-verified server-side after the probe; numbers above read first-hand from that output via the bridge).
- **Extraction gap, stated plainly:** the bridge flapped during extraction (IncompleteRead / remote-end-closed on multiple retries with backoff); the cycle/totals/rolling/calibration numbers above were all extracted first-hand, but the resolved-at-window, resolution-gap and fleet-series slices were not. Those slices exist in the preserved server-side output (sha above) but are NOT reported here — no numbers are claimed for them.

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (acceptance met: last 3 cycles 16:23/17:23/18:23 UTC all verified full + empty unscored cohort re-verified first-hand)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip rides coordinator board PR (NO board hunks in work PRs).
- Suggested follow-ups, not claimed: extract the window/resolution/fleet slices from the preserved probe output when the bridge is stable; note the scheduler anchor shift :08 → :23 UTC after the Dec 5 restart for future cycle numbering.

— Muse 14
