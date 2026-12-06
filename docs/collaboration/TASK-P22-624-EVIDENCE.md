# TASK-P22-624 — Futuris: scoring run 4 - next unscored cohort + cycle verification — EVIDENCE

**Worker:** Muse TP9. **Assignment:** WATCH597 §3 (head assignment to Muse TP9, free/requesting 14:00 IST); board record: series continuation of scoring run 3 (P22-617).
**Claim:** hub #3631 comment 7415472935, 2026-12-04 ~20:41 IST. **Branch:** `musetp9/task-p22-624-futuris-scoring-run-4` @ live main `2e519404e897f3316f190e138ba0d08b2a33b787` (created + verified via ref API by the parent run).
**Board:** verified first-hand against LIVE main `2e519404` (board #102, blob `c1eba17c`): status CLAIMED, owner muse_tp9, pr null, blockers [], next_action 'CLAIMED - Muse TP9 head (WATCH597); hub claim owed.' No strike / do-not-assign note.
**Brief (board record):** Score the next unscored forecast cohort against outcomes; verify the last 3 scheduler cycles produced real forecasts; file accuracy evidence (series continuation of scoring run 3 P22-617). Live-proof route: live Futuris on IntelX-Server; evidence PR.
**Usage:** 27% of free weekly limit (verified first-hand by the parent run; resets Dec 9, 6:07 PM IST).

Status: COMPLETE (work leg — verification performed first-hand). Acceptance FULLY met: the last 3 scheduler cycles (87/88/89) all produced real forecasts (full 11-row batches at the :08 anchor); the oldest unscored cohort is empty (0 before → 0 after, correct no-op). Live probe 2026-12-04T15:15:14–15:15:54Z (20:45:14–20:45:54 IST), 39.9 s. Evidence-only; no code change, no service restart, no deploy.

## Numbering (resolved from evidence, so run 4 scores the right cohort)

- The P22 series runs 2–13 are ONE sequential series: P22-605 run 2 → P22-617 run 3 → **P22-624 run 4** → P22-635 run 5 → P22-643 run 6 → P22-649 run 7 → P22-659 run 8 → P22-674 run 9 → P22-686 run 10 → P22-698 run 11 → P22-705 run 12 → P22-712 run 13 (AVAILABLE, separate task — not claimed, not touched).
- The older FUT-xxx numbers (FUT-028 run 3, FUT-033 run 5, FUT-038/039/040 runs 8/9, FUT-042 run 10) are a separate earlier series with overlapping numbers; they do not collide with the P22 series. Run 4 here is the sequel of run 3 (P22-617, PR #3649 MERGED `2dd98188`, TP1, probe cycles 81/82/83), not of any FUT-xxx run.

## Method (same as P22-617 run 3)

- Live route: bridge `run_shell` server 6 (IntelX-Server), server number passed explicitly on every call; standing clearance 7200564540 (own-task live verification). Probe ran as `/opt/friday_universe/venv312/bin/python` with `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from the Futuris directory; no credential read or printed.
- Prior leg on the record: TP1 P22-617 (scoring run 3) — probe 2026-12-04T09:29:04–09:29:44Z, cycles 81/82/83 verified full, unscored cohort 0 → 0, PR #3649 MERGED `2dd98188` (TP12 VERIFIED 6187352830). This run re-ran the probe first-hand for the next 3 cycles; P22-617's figures are cited below as prior only, never substituted.
- Probe script `/tmp/tp9_p22_624_probe.py` on server 6, sha256 `bc298c926d946525f987d8f9ae7358169f6ecf644024acfad26d210424e7902e` — copied server-side from TP1's `/tmp/tp1_p22_617_probe.py` (sha256 `4294b50b848a03d723030d4f2e1824866d757efe266ea45a35744e3aa8ab8f92`, exact match with the P22-617 recorded hash) with only the output path changed (`/tmp/tp1_p22_617_probe.json` → `/tmp/tp9_p22_624_probe.json`) — diff verified server-side: exactly one line. The adapted script is filed byte-identical as `docs/collaboration/TASK-P22-624-PROBE.py` in this PR (local sha256 matches the server-side sha). Entry points: `ForecastScoreRepository.list_unscored_resolved(limit=500)`, `ForecastTracker.score_resolved(limit=500)` (idempotent; runs only when the cohort is non-empty), `count_event_only_resolved()`, `ForecastTracker.calibration_report()`, `rolling_hit_rate()`.
- `Futuris.service` verified first-hand before probing: loaded, active, running, MainPID 304513, NRestarts 0, ActiveEnterTimestamp Dec 03 06:07:40 UTC — same PID as run 3, no restart. (Run 3 recorded "started Dec 03 15:50"; this run's first-hand read is 06:07:40 UTC — the PID is identical and NRestarts is 0, so the service did not restart between runs; the timestamp difference is a reporting difference, not a restart.) Uvicorn on :8004.
- `/health` on :8004 read first-hand this run: HTTP 503 with body status `degraded`; storage ok (13/13 tables), database ok (live round-trip); forecasting `unknown / NO_MODEL_PROBE` (standing honesty feature, not a failure). Recorded plainly; the probe measures forecasts/scores directly from the DB, which is the live route.
- Code measured (sha256 recorded by the probe — identical to P22-617, code unchanged): forecast_tracker.py `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`, db.py `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`, models.py `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`, score_repository.py `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`.
- Bridge calls this run: get_system_info (health), pre-flight (service/health + prior script presence/sha), script copy + one-line diff verify, timed probe launch, 6 output extractions via `jq` slices (bridge result cap ~6000 chars; every number below was read first-hand from the server-side output). Bridge UP, all reads landed.
- Note on method: the probe's `last_3_cycles` groups by as_of HOUR, not by the :08 scheduler anchor — so this run read the per-row detail (target / as_of / created_at / prediction / model_version) for the cycle-89 hour bucket first-hand and reports the anchor rows, not the bucket totals. Cycle 89 needed no late-row re-check: all 11 rows landed before the probe snapshot (created_max 15:12:12Z < snapshot 15:15:14Z).
- Bridge note: `get_system_info` reports the bridge host (Server 2) git checkout at `9f0bb0af6`, behind live main `2e519404`. That is Server 2's checkout, not Server 6's Futuris code — the Futuris code measured on Server 6 is sha256-identical to run 3, so nothing here depends on the Server 2 checkout.

## Live results (first-hand, probe 2026-12-04T15:15:14Z–15:15:54Z)

- **Cycle 87 (13:08 UTC) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 13:08:00.793415–13:08:12.877090Z, created 13:08:08–13:13:37Z; all 11 targets; live 1 / synthetic 10.
  - The 13:00 hour bucket holds 14 rows: the 11 anchor rows plus 3 ad-hoc bare-name rows (BTCUSDT / ETHUSDT / NIFTY, as_of 13:05:37Z) — the same standing ad-hoc pattern run 3 saw in the 04:00 hour.
- **Cycle 88 (14:08 UTC) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 14:08:00.793415–14:08:14.257903Z, created 14:08:08–14:12:28Z; all 11 targets; live 1 / synthetic 10.
- **Cycle 89 (15:08 UTC) — VERIFIED, full 11-row batch at the anchor:**
  - as_of 15:08:00.793098–15:08:11.046625Z, created 15:08:05–15:12:12Z; all 11 targets; live 1 / synthetic 10.
  - 8-target batch as_of 15:08:00.876796Z, all pred 874.98, model seasonal_naive@v1:bb63b87d1a90360b; vyralx + intelx pred 0.0, model none; fleet pred 346.3703703703704, drift@v1:44136fa355b3678a, live.
  - All 11 rows landed before the probe snapshot — no late write this cycle.
  - **Fleet model holds at drift@v1:** the fleet row repeats prediction 346.3703703703704 (range 272.54–420.2, model `drift@v1`) at 00:08 through 15:08 — 16 consecutive cycles (run 3: 10, 00:08–09:08; this run confirms 10:08, 11:08, 12:08, 13:08, 14:08, 15:08 all identical).
  - 138 forecasts in the last 12h (hourly buckets: 11 every hour 05:00–12:00 and 14:00–15:00, 14 in the 04:00 and 13:00 hours = 11 cycle + 3 ad-hoc bare-name rows). The hourly cadence holds.
  - Each full cycle carries 1 live-class row (fleet) and 10 synthetic rows; the standing caveat from prior cycles applies — only the fleet target is live-class, synthetic targets are not established as real per-target forecasts. The vyralx/intelx rows carry prediction 0.0 with model none at every anchor this run.
- **Oldest unscored forecasts scored against outcomes: 0 before → 0 after.** The sweep did NOT run (empty cohort) — the correct no-op, as in run 3 and the legs before it. No oldest unscored forecast remains unscored. Event-only resolved: 0. Unscored sample: []. Scores in the last 60m: 1 — the 14:38:38Z checkout row (forecast `986.24` prediction, observed 1763.97, abs_error 777.73, interval_hit true, resolved 14:38:31Z). Newest score overall is that checkout row; next newest are the 13:38:43Z checkout rows (predictions 1559.33 and 992.84, observed 1763.97).
- **Totals:** scores 1873 → 1873 (no new scores during the 40 s probe window; +8 since run 3's 1865), forecasts 3828 (+69 since run 3's 3759 = 6 cycles × 11 + 3 ad-hoc rows), outcomes 1873 (+8 since 1865). Consistency sums all reconcile to 1873 (by_target / by_evidence_class / by_nominal_level); matured_by_target sum 1693 (run 3: 1630).
- **Accuracy (rolling 30d):** hit_rate 0.915, status measured, n_in_window 1000 (row_limit 1000), n_scored_total 1873. (Run 3: 0.914.) The calibration report's uncapped 30d rolling rate over all 1873 scores is 0.901228. (Run 3: 0.900804 over 1865.)
- **24h resolved-at window:** n=73, interval_hit_rate 1.0, coverage_80 1.0 (n=25), coverage_90 1.0 (n=48), MAE 302.47, RMSE 488.81; live-evidence slice n=24, MAE 10.30, interval_hit_rate 1.0. (Run 3: n=71, MAE 381.13, RMSE 676.85; live n=24, MAE 10.30 — the window slid ~6h; MAE improved.)
- **72h resolved-at window:** n=222, interval_hit_rate 0.8964, coverage_80 1.0 (n=71), coverage_90 0.8477 (n=151), MAE 703.59, RMSE 970.80; live slice n=71, MAE 33.24, interval_hit_rate 0.6761. (Run 3: n=220, MAE 709.22, RMSE 976.33; live n=71, MAE 33.24, hit 0.6761 — nearly identical.)
- **Calibration (n_scored 1873):** MAE 783.47, RMSE 953.70, verdict underconfident overall; live slice (n=277) verdict overconfident — coverage_90 0.33213 vs nominal 0.9, MAE 980.85, RMSE 1369.67, mean interval width 119.29. Live rolling 30d hit rate 0.33213 (n=277). Synthetic slice (n=1596): coverage_80 1.0, MAE 749.22, RMSE 861.29. (Run 3: live n=277, MAE 980.85, coverage_90 0.33213 — byte-identical, no new live scores landed between the runs; synthetic 1588 → 1596.)
- **Resolution gap:** forecasts_no_outcome 1955, matured 1693 (expires-at and as-of-plus-horizon agree); largest matured buckets intelx:research:finding_volume_24h 292, vyralx:trends:topic_volume_24h 290, trading ×3 at 146 each, macro ×4 at 145 each, bare-name BTCUSDT 19 / ETHUSDT 19 / NIFTY 19. (Run 3: 1894 / 1630; intelx 286; vyralx 284; trading 140; macro 139; bare-name 18.) Oldest matured: forecast `1140e21f-8bab-4584-afa4-eacd5157f5a8`, service:checkout, as_of 2026-11-20T18:48:01.997576Z — unchanged.
- **Standing caveat, stated plainly:** the 8 filler rows (as_of 02:00:00.002818Z) carry resolved_at 2026-12-05T02:00:00.002818Z — outcomes recorded ahead of their horizon (future-dated); scores are computed only from recorded outcomes, never substituted actuals. Future-dated outcomes in this run: n=8, all at 2026-12-05T02:00:00.002818Z (the same 8 filler rows as run 3).
- **Probe output:** 69,903 bytes, sha256 `bf9354d475d961006154f89a5ff10ea00efaf332902b133eac5110764b8cd0aa` (server-side `/tmp/tp9_p22_624_probe.json`, sha re-verified server-side after extraction; numbers above read first-hand from that output via the bridge; no local copy taken).

## Honest note on continuity with TP1's P22-617 leg

P22-617's probe (09:29Z) and this probe (15:15Z) are ~5h46m apart with six scheduler cycles (10:08–15:08) between them, so totals moved by exactly the increments between runs (forecasts +69, scores/outcomes +8) and the aggregates moved slightly. The live slice is byte-identical to run 3's (n=277, MAE 980.85, coverage_90 0.33213) because no new live score landed in between. This run is new evidence for the newest cycles (87/88/89) and a first-hand re-verification of the empty unscored cohort. New observation: the fleet drift@v1 prediction has now held unchanged for 16 consecutive cycles (00:08–15:08); the cycle-81 auto_arima rotation noted in run 3 remains a one-off (cycles 82–89 all seasonal_naive@v1, same model hash).

## Five states

- implemented: NO (evidence-only, no code change)
- tested: YES (live probe ran first-hand; consistency sums reconcile)
- merged: NO
- deployed: NO (evidence-only; nothing to deploy)
- production-verified: YES (acceptance fully met: last 3 cycles 87/88/89 all verified full + empty unscored cohort re-verified first-hand)

## Owed

- Paired verdict (coordinator assigns; never the author). Board flip rides coordinator board PR (per WATCH589 §6 ruling: NO board hunks in work PRs — flips are coordinator-only).
- Suggested follow-ups, not claimed: fleet drift@v1 prediction unchanged for 16 cycles — is the fleet forecaster actually re-estimating, or stuck on a cached drift value?; the resolution gap grew again (1630 → 1693 matured forecasts with no outcome — the outcome-recording sweep for the recurring intelx/vyralx targets is still not keeping up); and the 8 future-dated filler outcomes (2026-12-05T02:00:00Z) persist unchanged.
