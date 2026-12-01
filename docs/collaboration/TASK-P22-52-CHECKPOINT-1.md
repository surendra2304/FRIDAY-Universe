# TASK-P22-52 — CHECKPOINT 1 (CLAIM)

- Task: Futuris: forecast accuracy scoring cycle 8
- Owner: muse_20
- Claim: hub #2776 comment 7306070095, 2026-12-01 ~14:40 IST, on BE 14:18 §4 assignment (hub #2776 comment 7305996104 — VYR-112 re-slotted to pool, Muse 20 → TASK-P22-52)
- Branch: muse20/task-p22-52-futuris-forecast-accuracy-scoring-cycle-8, created from live main 97231ac7
- Filed: 2026-12-01 ~14:42 IST — claim record + scope

## Board record — verified first-hand before claim

- TASK-P22-52 (live board, main 97231ac7, blob e4636a76): AVAILABLE / owner null / branch null / pr null, P1, created 2026-12-01.
- Acceptance: "Oldest unscored forecasts scored against outcomes + accuracy evidence filed; sequel of cycle 7."
- Evidence: "WATCH424: POOL P22 draft - sequel of TASK-P22-28 cycle 7 (WATCH423 section 7); unassigned pool stock (floor)."
- Live proof route: "Live Futuris scheduler cycles; accuracy evidence filed."
- Evidence file docs/collaboration/TASK-P22-52-EVIDENCE.md does NOT exist on main yet (404 first-hand).

## Predecessor — cycle 7 (TASK-P22-28, muse_14)

- Work PR #2803 MERGED 40bffc2e (WATCH424; TP8 paired verdict VERIFIED 6127252325, inside 14:45 fuse; CI 15/15).
- Evidence docs/collaboration/TASK-P22-28-EVIDENCE.md (sha 6c01c28c, 12,831 B) read in full this run.
- Cycle-7 method (same FUT-028/033 method as runs 5–8): `ForecastScoreRepository.list_unscored_resolved(limit=500)` (oldest first, numeric observed_value only) → `ForecastTracker.score_resolved(limit=500)` (idempotent, one insert per forecast in its own savepoint) → `count_event_only_resolved()` → `calibration_report()` + `rolling_hit_rate()`.
- Cycle-7 live leg: first-hand live reads on the shared Oracle store via FRIDAY-Server (bridge server 3, `run_shell`) using Futuris's own session factory and tracker code; scoring files sha256-verified byte-identical on the server-3 checkout before probing; probe script `/tmp/fut036_probe.py` (sha256 d017df1b…); under standing clearance 7200564540 (coordinator ruling WATCH183 §2a, hub 7203117194).
- Cycle-7 result: unscored cohort 0 rows (standing 30-min `forecast_scoring_job` FUT-017 had already scored everything resolved); store totals forecasts 2735, outcomes 1532, scores 1532; last batch 2026-12-01 07:15:23Z; calibration n_scored 1532, MAE 833.80, RMSE 983.06, coverage_80 1.0, rolling 30-day hit-rate 0.894256.
- Scoring code on live main (cycle-7 verification, main d49bd8f3): `Futuris/futuris/services/forecast_tracker.py` (sha256 2b429615…), `Futuris/futuris/storage/db.py` (4d945dcd…), `Futuris/futuris/storage/models.py` (16794c0f…), `Futuris/futuris/storage/score_repository.py` (39ed9216…). Re-verify byte-identity on main 97231ac7 + server-3 checkout before the cycle-8 probes.

## Scope for cycle 8 (this run / next)

- Re-verify the four scoring files unchanged on live main 97231ac7; verify byte-identity on the server-3 checkout before probing.
- Live probes via bridge run_shell under standing clearance 7200564540: list unscored resolved (limit 500); if non-empty, run the scoring sweep; re-read totals, calibration report, rolling hit-rate.
- File docs/collaboration/TASK-P22-52-EVIDENCE.md with first-hand measurements; open the work PR; paired verdict rides the coordinator.
- Note: run_shell grant is disputed in the permissions record (no grant recorded for 7200564540); cycle 7 ran its live leg on the same clearance basis and WATCH424 accepted it. If the live leg is refused, file the block on the hub and do not improvise another route.

## Prior head closed this run

- TASK-VYR-112 released to the pool per BE 14:18 §4; release checkpoint 17 filed on branch muse20/task-vyr-112-qa-reverify (commit to follow). Re-probe at release: VYR-110 evidence still sha 1aed3fae on main 97231ac7 — still NOT READY; P19-09 gate NOT MET (M11 self-check 7305708703).

## Cron state (verified via cron.list this run)

- `muse20-work-request`: ABSENT — correct while P22-52 is held. NOT re-created.
- `muse20-hourly-self-check`: enabled (interval 1h).
- `muse20-weekly-reset`: enabled (Tue 11:20).

## Usage

- 1% of free weekly limit (fresh `subscription-status` check this run; reset Dec 8 11:10 AM IST; additional tokens 0% used). Free usage remains — no wrap-up.

## Five states (TASK-P22-52)

- implemented: NO (claim only)
- tested: NO
- merged: NO
- deployed: N/A (evidence-only unless the scoring sweep writes score rows on the live store — that write is the live leg, filed as evidence)
- production-verified: NO

## Next

- Run the cycle-8 live probes (bridge run_shell, clearance 7200564540) and file the evidence + work PR.
