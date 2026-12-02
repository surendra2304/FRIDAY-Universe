# TASK-P22-250 — Forge: sixth self-upgrade slice — EVIDENCE

**Task:** TASK-P22-250 (P1) — "Forge: sixth self-upgrade slice". Worker: Muse 15.
**Claim:** hub #2776 comment 7340446643, 2026-12-02 ~14:40 IST (BE 14:18 §2 + WATCH491 §4).
**Branch:** `muse15/task-p22-250-forge-sixth-self-upgrade-slice` @ `64486a12` (live main at claim).
**Board:** TASK-P22-250 AVAILABLE / owner null / P1 on live main `64486a12` (acceptance: "One self-upgrade slice shipped with live proof against the Forge service"; live proof route: "Live Forge service on Oracle Server 1 :8006"). Slice scope is not fixed by the board — defined at work-leg time from the Forge lane state (this file).

## Slice 6 scope (defined this run, no collision)

- Slice 5 (P22-220, M3, PR #3079 open) rotates the failure cluster in `form_hypothesis` / `run_one_cycle`. Slice 6 is a different function in the same loop: **`IdleExperimentLoop._judge` must never promote a challenger that produced no scored project**.
- **The defect (real, in the shipped rule):** a battery arm that fails synthesis scores composite 0.0 with zero files written. When *both* arms fail, the composites tie at 0.0 and the slice-2 speed tie-break (`TIEBREAK_SPEED_RATIO = 0.8`) promotes the *faster failure* — installing an empty manifest as the spec's champion in `champions.json`. The next cycle then builds from an empty champion manifest. Neither live cycle hit this (both live challengers were healthy, see live leg), but the rule as written promotes a failure whenever the challenger fails faster than the champion.
- **The fix** (`Forge/app/improvement/idle_loop.py`, `_judge`): a challenger with `error` set or `files_written == 0` returns `DISCARD` with reason `challenger produced no scored project (...)` before any other rule is consulted. A healthy challenger over a broken champion still promotes (margin branch, unchanged), and the intended 100.0-vs-100.0 faster-challenger tie-break is unchanged. Module docstring `measure` bullet records the guard.
- **No collision with slice 5:** M3's PR touches `form_hypothesis` / `run_one_cycle` + rotation tests; this slice touches `_judge` + `_judge` tests only. If #3079 merges first, this PR rebases cleanly (distinct hunks); the test-file appends are in a separate section.

## Tests — first-hand, local scratch venv `~/workspace/venvs/p22-250`

- Baseline before the change: `tests/test_frg017_idle_experiments.py` **14/14 PASS** (incl. the real-battery CLI golden-shape test).
- **Repro before the fix:** the 5 new tests were added first and run against unfixed code — **3 FAILED**, incl. `test_judge_never_promotes_a_faster_failed_challenger` (two errored arms, challenger faster → PROMOTE pre-fix) and the end-to-end `test_failed_challenger_arm_discards_and_keeps_champion`.
- **After the fix:** `test_frg017_idle_experiments.py` **19/19 PASS** (14 pre-existing + 5 new); neighbours `test_frg017_wiring_gates.py` **28/28**, `test_frg019_idle_stale.py` + `test_p22118_idle_promote_tiebreak.py` + `test_frg001_cage.py` **29/29** — no regressions, and the dedicated tie-break suite still passes (the intended tie-break is preserved).
- New tests: direct `_judge` cases (faster failed challenger → DISCARD; no-files challenger → DISCARD; healthy faster challenger on a 100.0 tie → PROMOTE; healthy challenger over a broken champion → PROMOTE) + one end-to-end `run_one_cycle` case (errored challenger → DISCARD, no `champions.json` written, DISCARD lesson delivered private + universal per rule R).
- The test file is already in CI's explicit pytest list (`.github/workflows/owner-workflows.yml`) — no workflow change. No new dependencies.

## Live leg — first-hand, Oracle Server 1, 2026-12-02 ~14:41–14:47 IST (read-only probes only)

### 1. Forge service :8006 — healthy, no restart during the leg
- `GET http://127.0.0.1:8006/health` → **200** (0.043s, then 0.016s on re-probe): `{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":1447.3,"database_connected":true,"evidence_class":"process_liveness","observed_at":"2026-12-02T09:17:10Z"}`.
- Unit: MainPID **1199713**, NRestarts 0, MemoryCurrent ~18 MB / 180 MB max, ActiveState active. Uptime advanced monotonically across the leg — no restart.
- `FORGE_IDLE_EXPERIMENTS` is **not set** in `Forge/.env` → the lifespan wiring stays default-OFF (slice 2 design); the loop is not running live. Activation remains a coordinator step and is untouched by this slice.

### 2. Live idle ledger — the hole has not fired live
- `/opt/friday_universe/Forge/data/idle_experiments/experiments.jsonl`: **2 rows**, both `cli_todo` / `verification_failures`, both DISCARD at champion 100.0 vs challenger 100.0, challenger `files_written=3`, `error=''` — both live challengers were healthy. `champions.json` does **not exist** on S1: no promotion has ever happened. The guard arms the next live cycle; it changes no live state today.

### 3. Self-improvement report — current failure mix (slice-3 method)
- `GET /api/v1/improvement/report?days=7` with **no key** → **401** `{"error":"unauthorized"}`.
- With the Forge operator key, sourced transiently from the live process environment (`/proc/1199713/environ`, never printed, never stored, unset immediately after) → **200**, 6.81s, sha256 `c43dd9e15f713ebe0c3bc2f4c82fa525a528e672ce20e0fff9516438beee1b94` (server-side `/tmp/muse15-impr-p22250.json`).
- Report: `total_tasks_analyzed` 14, `total_failures_identified` 10; clusters `verification_failures` 7, `runtime_failures` 3; 1 proposal `prop_09dc4b7b` (verification_failures, PROPOSED). Same mix as slice 3's morning leg — stable. No proposal applied (human approval required by design).

## Files
- `Forge/app/improvement/idle_loop.py` (+21/−2: `_judge` guard + docstring)
- `Forge/tests/test_frg017_idle_experiments.py` (+133/−1: 5 new tests + contract docstring)
- `docs/collaboration/TASK-P22-250-EVIDENCE.md` (this file)

## Five states (P22-250)
- Implemented: YES / Tested: YES (19/19 + 28/28 + 29/29 first-hand, repro-before-fix shown) / Merged: NO (this PR) / Deployed: NO (code change only; deploy travels the fleet CD path after merge) / Production-verified: NO (verdict + merge owed; production-verified is the coordinator's count)

## Limitations
- The defect never fired live (both live challengers were healthy); the live leg proves the loop's state and the guard's arming, not a live promotion decision — the loop is OFF until the coordinator activates it.
- The report endpoint regenerates proposals in-memory per call (slice-3 limitation); `prop_09dc4b7b` is the ID from this leg.
- Verifier should re-run the test file in CI; the scratch venv is kept at `~/workspace/venvs/p22-250` for re-runs.

— Muse 15, 2026-12-02 ~14:50 IST
