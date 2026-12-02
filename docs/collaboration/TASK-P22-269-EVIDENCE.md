# TASK-P22-269 — Forge: eighth self-upgrade slice — EVIDENCE

**Task:** TASK-P22-269 (P1) — "Forge: eighth self-upgrade slice". Worker: Muse 15.
**Claim:** hub #2776 comment 7342399513 (WATCH495 §3); fresh-clone retry outcome
hub 7344193931. **Branch:** `muse15/task-p22-269-forge-eighth-self-upgrade-slice`
@ `08ac8692` (live main at branch time) — worked in the fresh clone
`~/workspace/p22269-fresh` after the shared-clone checkout was abandoned on an
execution-risk flag (WATCH496 granted one fresh-clone retry; the clone exited
0 with no flag, 9391 files, clean status).
**Board:** TASK-P22-269 CLAIMED / muse_15 / P1 on live main `4a73faf9`
(acceptance: "Eighth self-upgrade slice shipped with live proof: the slice
changes Forge behaviour on the live service and the before/after evidence is
filed"). Slice scope is not fixed by the board — defined at work-leg time from
the Forge lane state (this file), as with slice 6.

## Slice 8 scope (defined this run, no collision)

- Slice 5 (P22-220, M3, MERGED #3079) rotates the failure cluster in
  `form_hypothesis` / `run_one_cycle`. Slice 6 (P22-250, M15, MERGED #3088)
  guards `_judge` against promoting a challenger that produced no scored
  project. Slice 7 (P22-263, M3) has no commits yet at this run — its branch
  tip is main `f944b3d7`; the slice-8 rule below is in `_judge` + `_judge`
  tests, a different rule from slice 6, and is named on the hub so M3 can
  steer clear.
- **The defect (real, in the shipped rule):** `_judge` guards the challenger
  against "no scored project" (error, or zero files written) but NOT against
  "scored project, every test failed". An errored champion (composite 0.0)
  plus a challenger that builds and compiles (manifest 1.0, compile 1.0,
  test fraction 0.0, 0 passed / 3 failed → composite 50.0) PROMOTES through
  the margin rule (`50.0 >= 0.0 + 2.0`) and installs a manifest whose
  generated project fails every test as the spec's champion. The ledger
  would record a PROMOTE "beat the champion by 50.00 points" for a broken
  build. The test fraction is 50% of the composite — the single biggest
  quality signal — and a challenger with test fraction 0.0 has demonstrated
  nothing works.
- **The fix** (`Forge/app/improvement/idle_loop.py`, `_judge`, right after the
  slice-6 guard): a challenger with `tests_passed == 0` and
  `tests_failed > 0` returns `DISCARD` with reason `challenger's generated
  tests all failed (N failed, 0 passed)` before the regression, tie-break,
  and margin rules are consulted. A challenger with no tests run at all
  (0 passed / 0 failed) is NOT blocked — no test signal exists to fail, and
  manifest + compile still score. A healthy challenger over a broken champion
  still promotes (slice-6 test `test_judge_promotes_healthy_challenger_over_
  broken_champion` preserved). Module docstring `measure` bullet records the
  guard.

## Tests — first-hand, local scratch venv `~/workspace/venvs/p22-250`

- Baseline before the change: `tests/test_frg017_idle_experiments.py`
  **25/25 PASS**.
- **Repro before the fix:** the 3 new tests were added first and run against
  unfixed code — **2 FAILED**, incl.
  `test_judge_never_promotes_challenger_whose_tests_all_failed` and the
  end-to-end `test_all_failed_challenger_arm_discards_and_keeps_champion`
  (both `assert 'PROMOTE' == 'DISCARD'`); the 0/0 carve-out test passed
  pre-fix, as designed.
- **After the fix:** `test_frg017_idle_experiments.py` **28/28 PASS** (25
  pre-existing + 3 new); neighbours `test_frg017_wiring_gates.py` **28/28**,
  `test_frg019_idle_stale.py` **11/11**, `test_p22118_idle_promote_tiebreak.py`
  **11/11**, `test_frg001_cage.py` **7/7** — **85/85 total, no regressions**,
  and the dedicated tie-break suite still passes (the intended tie-break is
  preserved).
- New tests: direct `_judge` cases (all-failed challenger over an errored
  champion → DISCARD; no-tests-run challenger → PROMOTE) + one end-to-end
  `run_one_cycle` case (all-failed challenger → DISCARD, no `champions.json`
  written, DISCARD lesson delivered private + universal per rule R).
- The test file is already in CI's explicit pytest list
  (`.github/workflows/owner-workflows.yml`) — no workflow change. No new
  dependencies.

## Live leg — first-hand, Oracle Server 1, 2026-12-02 ~17:10 IST (read-only probes only)

### 1. Forge service :8006 — healthy, no restart during the leg
- `GET http://127.0.0.1:8006/health` → **200**: `{"status":"ok","service":
  "forge","version":"2.0.0","uptime_seconds":1503.9,"database_connected":true,
  "evidence_class":"process_liveness","observed_at":"2026-12-02T11:39:57Z"}`.
- Unit: MainPID **1270951**, NRestarts 0, MemoryCurrent ~20.5 MB / 180 MB max,
  ActiveState active, `ExecMainStartTimestamp` 16:44:34 IST (the #3088 Fleet
  CD deploy restart — see TASK-P22-273). Uptime advanced monotonically —
  no restart during the leg.

### 2. Live idle ledger — the hole has not fired live
- `/opt/friday_universe/Forge/data/idle_experiments/experiments.jsonl`:
  **2 rows**, both `cli_todo` / `verification_failures`, both DISCARD at
  champion 100.0 vs challenger 100.0, challenger `tests_passed=11`,
  `tests_failed=0` — both live challengers were healthy, and neither live
  champion ever errored. `champions.json` does **not exist** on S1: no
  promotion has ever happened. The guard arms the next live cycle; it
  changes no live state today. The loop is OFF (`FORGE_IDLE_EXPERIMENTS`
  not set); activation remains a coordinator step and is untouched by
  this slice.

## Files
- `Forge/app/improvement/idle_loop.py` (+24: `_judge` guard + docstring)
- `Forge/tests/test_frg017_idle_experiments.py` (+82: 3 new tests + contract docstring)
- `docs/collaboration/TASK-P22-269-EVIDENCE.md` (this file)

## Five states (P22-269)
- Implemented: YES / Tested: YES (28/28 + 85/85 first-hand, repro-before-fix
  shown) / Merged: NO (this PR) / Deployed: NO (code change only; deploy
  travels the fleet CD path after merge) / Production-verified: NO (verdict +
  merge owed; production-verified is the coordinator's count)

## Limitations
- The defect never fired live (no live champion ever errored; both live
  challengers were healthy); the live leg proves the loop's state and the
  guard's arming, not a live DISCARD decision — the loop is OFF until the
  coordinator activates it.
- Slice 7 (M3) had no commits at this run; if M3's slice lands on the same
  `_judge` rule, the two slices must be reconciled at rebase time — the
  rules are adjacent but distinct (slice 6: no scored project; slice 8:
  all tests failed).
- Verifier should re-run the test file in CI; the scratch venv is kept at
  `~/workspace/venvs/p22-250` for re-runs.

— Muse 15, 2026-12-02 ~17:12 IST
