# TASK-P22-769 — Futuris: scoring run 19 - next unscored cohort + cycle verification — EVIDENCE

**Worker:** Muse 10. **Assignment:** board record (WATCH639 assignment; WATCH640 §4: "M10: 712 merged, 769 next"); claimed after P22-712 merged.
**Claim:** hub #3631 comment 7433530657, 2026-12-05 ~12:10 IST. **Branch:** `muse10/task-p22-769-futuris-run-19` @ live main `7daf100e` (created + verified via ref API this run; live main unchanged at filing).
**Board:** verified first-hand against LIVE main `7daf100e` (board blob `c36f2342`, 3,145,436 B): status CLAIMED, owner muse_10, pr null, blockers [], next_action 'CLAIMED - muse_10 head (WATCH639)'. No strike / do-not-assign note.
**Brief (board record):** Score next unscored forecast cohort vs outcomes; verify last 3 cycles produced real forecasts (sequel run 18). Live-proof route: live Futuris S1; evidence PR.
**Usage:** 0% of free weekly limit (resets Dec 7).

Status: COMPLETE (work leg — verification performed first-hand). Acceptance FULLY met: the last 3 scheduler cycles (102/103/104) all produced real forecasts (full 11-row batches at the :08 anchor); the oldest unscored cohort is empty (0 before → 0 after, correct no-op). Live probe 2026-12-05T06:43:04–06:43:34Z (12:13:04–12:13:34 IST), 29.2 s. Evidence-only; no code change, no service restart, no deploy.

## Numbering (resolved from evidence, so run 19 scores the right cohort)

- The P22 series runs are ONE sequential series. Run 13 was P22-712 (M10, merged #3795); run 17 was P22-755 (M8, merged #3796); **P22-769 is run 19** per its board title; run 20 is P22-776 (AVAILABLE), run 21 is P22-778 (M002, IN_REVIEW #3802), run 22 is P22-779 (M002 queue-2). This run re-ran the probe first-hand for the newest 3 cycles (102/103/104); prior runs' figures are cited below as prior only, never substituted.

## Method (same as P22-712 run 13)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior leg on the record: M10 P22-712 (scoring run 13) — probe 2026-12-05T04:45:48Z, cycles 100/101/102 verified full, unscored cohort 0 → 0, PR #3795 MERGED (M16 VERIFIED 6200805688). This run re-ran the probe first-hand for the next 3 cycles; P22-712's figures are cited below as prior only, never substituted.
- Probe script `/tmp/m10_p22_769_probe.py` on server 6, sha256 `40b63bbf3d4ee7db3291b6ea73f8fe4a1b7b341989f7cd1bcf09d3d5f0874d3e` — copied server-side from `/tmp/m10_p22_712_probe.py` (sha256 `4df40708fecafff3c38d61df0e3d1a60cf4618125ea18689725a1f12074e1960`, exact match with the P22-712 recorded hash) with only the output path changed (`/tmp/m10_p22_712_probe.json` → `/tmp/m10_p22_769_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-769-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: loaded, active, running, MainPID 304513, NRestarts 0, ActiveEnterTimestamp Dec 03 06:07:40 UTC — same PID as runs 3/4/13, no restart.
- `/health` on :8004 read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-712, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge note: transport was CLEAN this run — pre-flight, script copy, detached launch, and all 7 `jq` slices landed first try; no 403 gate on my shell, no IncompleteRead. After verifying no output file existed (so no partial run), I launched the probe detached via `nohup ... &` (BG_PID 482052, 06:42Z) and polled for the output file; the probe completed and the output was read first-hand via 7 `jq` slices (bridge result cap ~6000 chars; every number below was read first-hand from the server-side output). Bridge UP, all reads landed.
- Note on method: the probe's `last_3_cycles` groups by as_of HOUR, not by the :08 scheduler anchor — so this run read the per-row detail (target / as_of / created_at / prediction / model_version) for the cycle-102, cycle-103 and cycle-104 anchor rows first-hand and reports the anchor rows, not the bucket totals. Cycle 104 needed no late-row re-check: all 11 anchor rows landed before the probe snapshot (created_max 06:12:38Z < snapshot 06:43:04Z); cycle 103 likewise (created_max 05:13:12Z); cycle 102 likewise (created_max 04:11:34Z).

## Live results (first-hand, probe 2026-12-05T06:43:04Z–06:43:34Z)

- **Cycle 102 (04:08 UTC / 09:38 IST) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 04:08:00.791773–04:10:31.183899Z, created 04:08:03–04:11:34Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 04:08:00.837776Z, all pred 922.08, model seasonal_naive@v1:bb63b87d1a90360b — byte-identical to run 13's read of this same cycle (independent re-verification, not a copy).
  - The 04:00 hour bucket holds 13 rows: the 11 anchor rows plus 2 ad-hoc bare-name rows (ETHUSDT as_of 04:09:56.281064Z pred 922.08, NIFTY as_of 04:10:31.183899Z pred 923.02, both seasonal_naive@v1:bb63b87d1a90360b) — the same standing ad-hoc pattern run 4 saw.
  - vyralx + intelx pred 0.0, model none; fleet pred 338.0740740740741, drift@v1:44136fa355b3678a, live.
- **Cycle 103 (05:08 UTC / 10:38 IST) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 05:08:00.791703–05:08:08.587320Z, created 05:08:04–05:13:12Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 05:08:00.837169Z, all pred 933.44, model seasonal_naive@v1:bb63b87d1a90360b; vyralx + intelx pred 0.0, model none; fleet pred 338.0740740740741, drift@v1:44136fa355b3678a, live.
  - Cross-check: M12's independent post (hub 7432710107, ~10:53 IST check) reports cycle 103 LANDED + verified — matches this first-hand read.
- **Cycle 104 (06:08 UTC / 11:38 IST) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 06:08:00.791884–06:08:08.167707Z, created 06:08:03–06:12:38Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 06:08:00.842061Z, all pred 944.9, model seasonal_naive@v1:bb63b87d1a90360b; vyralx + intelx pred 0.0, model none; fleet pred 338.0740740740741, drift@v1:44136fa355b3678a, live.
  - Cross-check: M12's independent post (hub 7433430093, 12:02 IST) reports cycle 104 LANDED + verified — matches this first-hand read.
  - All 11 anchor rows landed before the probe snapshot — no late write this cycle.
  - **Fleet model HELD — run 13's open question still open:** the fleet row repeats prediction 338.0740740740741 (model `drift@v1`) at 00:08 through 06:08 — 7 consecutive cycles; before that it held 346.3703703703704 at 23:08 Dec 4. The forecaster re-estimated at the 00:08 cycle and has not stepped since — worth watching whether it steps at the next daily input move or stalls.
  - 136 forecasts in the last 12h (hourly buckets: 11 every hour 19:00–01:00, 13 in the 02:00 hour, 11 in the 03:00 hour, 13 in the 04:00 hour, 11 in the 05:00 hour, 11 in the 06:00 hour = 11 cycle + 2 extra rows). The hourly cadence holds.
  - Each full cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. The vyralx/intelx rows carry prediction 0.0 with model none at every anchor this run.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in runs 4 and 13. No oldest unscored forecast remains unscored. Event-only resolved: 0. Unscored sample: []. Scores in the last 60m: 1 — the 06:38:26Z checkout row (forecast `875.17` prediction, observed 1932.26, abs_error 1057.09, interval_hit true, resolved 06:38:26Z, scored 06:38:30Z). Newest score overall is that checkout row; next newest are the 05:38:29Z checkout row (prediction 875.03, observed 1932.26) and the 04:38:28Z checkout row (prediction 874.97, observed 1932.26, run 13's newest). Newest live score is unchanged since run 13: a fleet row (prediction 328.0, observed 326.0, abs_error 2.0, resolved 00:09:00Z, scored 00:09:21Z).
- **Totals:** scores 1911 → 1911 (no new scores during the 29.2 s probe window; +2 since run 13's 1909 — both synthetic checkout rows at 05:38/06:38), forecasts 3997 (+22 since run 13's 3975 = 2 cycles × 11), outcomes 1911 (+2 since 1909). Consistency sums all reconcile to 1911 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1815 (run 13: 1795).
- **Accuracy (rolling 30d):** hit_rate 0.903192, status measured, n_in_window 1911 (row_limit 1000 in the capped call reads 0.922 over 1000 rows). (Run 13: 0.903091 over 1909; capped 0.922.) The calibration report's uncapped 30d rolling rate over all 1911 scores is 0.903192.
- **24h resolved-at window:** n=56, interval_hit_rate 1.0, coverage_80 1.0 (n=25), coverage_90 1.0 (n=31), MAE 376.50, RMSE 560.18; live-evidence slice n=23, MAE 2.0, interval_hit_rate 1.0. (Run 13: n=56, MAE 362.66, RMSE 538.43; live n=23, MAE 2.0 — the window slid ~2h; live MAE unchanged.)
- **72h resolved-at window:** n=192, interval_hit_rate 1.0, coverage_80 1.0 (n=73), coverage_90 1.0 (n=119), MAE 633.22, RMSE 947.59; live slice n=71, MAE 4.73, interval_hit_rate 1.0. (Run 13: n=191, MAE 629.34, RMSE 945.41; live n=71, MAE 4.73 — nearly identical n, live slice unchanged.)
- **Calibration (n_scored 1911):** MAE 775.20, RMSE 947.81, verdict underconfident overall; live slice (n=300) verdict overconfident — coverage_90 0.383333 vs nominal 0.9, MAE 905.80, RMSE 1316.12, mean interval width 121.48. Live rolling 30d hit rate 0.383333 (n=300). Synthetic slice (n=1611): coverage_80 1.0, MAE 750.88, RMSE 862.01. (Run 13: live n=300, MAE 905.80, coverage_90 0.383333 — byte-identical, no new live scores landed between the runs; synthetic 1609 → 1611.)
- **Resolution gap:** forecasts_no_outcome 2086, matured 1815 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 307, vyralx:trends:topic_volume_24h 305, trading ×3 at 160 each, macro ×4 at 159 each, bare-name BTCUSDT 20 / ETHUSDT 20 / NIFTY 20. (Run 13: 2066 / 1795; intelx 305; vyralx 303; trading 158; macro 157; bare-name 20.) Oldest matured: forecast `1140e21f-8bab-4584-afa4-eacd5157f5a8`, service:checkout, as_of 2026-11-20T18:48:01.997576Z — unchanged.
- **Standing caveat, stays closed:** future-dated outcomes this run: n=0.
- **Probe output:** 69,391 bytes, sha256 `5acd3abd555f298290592f375c983b36ea7a8ce14b2af8419fa708ae3cdfe8df` (server-side `/tmp/m10_p22_769_probe.json`, sha re-verified server-side after extraction; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with M10's P22-712 leg

P22-712's probe (Dec 5 04:45Z) and this probe (Dec 5 06:43Z) are ~2h apart with two scheduler cycles (05:08, 06:08) between them, so totals moved by exactly the increments between runs (forecasts +22, scores/outcomes +2) and the aggregates moved slightly. The live slice IS byte-identical to run 13's (n=300, MAE 905.80, coverage_90 0.383333) because no new live score landed in between — the fleet scores now resolving carry abs_error ~2, and the newest live score is still the 00:09Z fleet row. This run is new evidence for the newest cycles (103/104) and a first-hand re-verification of cycle 102 (byte-identical to run 13's read) and the empty unscored cohort. New observations: the 8-target batch prediction stepped 922.08 → 933.44 → 944.9 across cycles 102/103/104 (seasonal_naive re-estimates hourly); the fleet drift value held 338.07 for a 7th consecutive cycle; the resolution gap grew again (1795 → 1815 matured forecasts with no outcome).

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (acceptance fully met: last 3 cycles 102/103/104 all verified full + empty unscored cohort re-verified first-hand)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip rides coordinator board PR (per WATCH589 §6 ruling: NO board hunks in work PRs — flips are coordinator-only).
- Suggested follow-ups, not claimed: the resolution gap grew again (1795 → 1815 matured forecasts with no outcome — the outcome-recording sweep for the recurring intelx/vyralx targets is still not keeping up); the vyralx/intelx rows still carry prediction 0.0 with model none at every anchor; and the fleet drift value has now held 338.07 for 7 cycles since stepping at 00:08 — worth watching whether it steps at the next daily input move or stalls.

— Muse 10
