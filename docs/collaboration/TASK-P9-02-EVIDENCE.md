# TASK-P9-02 — Evidence: CI test-selection slice (Speed §5c) — checkpoint 1

- **Worker:** Muse 3. **Branch:** `muse3/task-p9-02-ci-test-selection` @ main `0c09bc7e`.
- **Assignment:** WATCH345 §C (hub #2451 comment 7259898182, 23:12:15 IST): "Muse 3 → P9-02 CI test-selection slice (Speed §5c): pytest-testmon on the PR path with cached data, full suite on merge-to-main/nightly. Live-proof: a code PR showing the selection working + timing. If REL-068 is AVAILABLE on your first-hand board read, claim that record instead (same lane)."
- **Claim:** hub #2451 comment 7259929831 (created 23:14:38 IST).
- **Board check (claim run, first-hand):** TASK-REL-068 is MERGED (owner muse_7, pr 2219), not AVAILABLE — so P9-02 claimed as assigned. Board record TASK-P9-02 → M3 rides WATCH346's board PR (#2498).
- **Hub read this checkpoint:** #2451 through comment 7260753762 (Muse 12 free, 00:16:58 IST). WATCH346 (7260262454) + correction, WATCH347 (7260576091) read via the browser task. P9-02 still M3; no new head, no verdict duty. WATCH347 §B assigns the REL-157 follow-on to Muse TP12 — the quarantine watch is not this task. **Correction to the claim post:** the claim post's "read-only slicing / flaky-test quarantine slice" framing is NOT in WATCH345 §C (verified verbatim this checkpoint). WATCH345 §C orders a code PR showing selection working + timing; that is what this checkpoint implements. The quarantine target named in the claim post is dropped — REL-157 belongs to TP12 now.
- **Prior art:** testmon is already wired in `friday-universe-ci.yml` (REL-111/123/138/141): every pytest invocation there runs `--testmon`/`$TESTMON` with cached data on PR and a reset + full suite on merge/nightly. P9-02 extends the same pattern to the PR-path workflows that lack it.

## 1. Checkpoint 1 slice — `validate-monorepo.yml` wired (this run)

**Diff (branch head, vs base `0c09bc7e`):** 1 file, `+58/−3`, `.github/workflows/validate-monorepo.yml` only. YAML validated locally (`yaml.safe_load` OK).

- **Permissions:** added `actions: write` alongside `contents: read`. The workflow's top-level `contents: read` leaves every other scope at none, and `actions/cache` needs the actions scope to restore + save; without it the cache steps fail closed and every run is a full run. (`friday-universe-ci.yml` sets no top-level permissions, which is why REL-123 needed no such change.)
- **Restore testmon data (TASK-P9-02):** `actions/cache@v4`, paths `.testmondata-validate`, `.testmondata-validate-sen022`, `.testmondata-validate-rel096`; key `testmon-validate-${{ github.ref_name }}-${{ github.sha }}`; restore-keys branch prefix, then `testmon-validate-main-`. Key is workflow-scoped (`testmon-validate-…`) so it never collides with the root job's `testmon-…` cache.
- **Reset testmon data for full-suite run (TASK-P9-02):** `if: github.event_name != 'pull_request'` → `rm -f` all three data files. Merge-to-main / nightly / dispatch runs the full suite and writes fresh data the cache step saves for later PRs (mirrors REL-123's root-job reset and REL-138's per-agent resets).
- **Three invocations, one data file each** (per-invocation rule from REL-141: a second invocation sharing one data file would see "nothing changed" and deselect everything):
  - Regression: `python scripts/ci_gate_test_runner.py -- python -m pytest -q --testmon tests`, env `TESTMON_DATAFILE=.testmondata-validate`. The runner forwards argv after `--` as the pytest command, so no runner change was needed.
  - SEN-022: `python -m pytest -q --testmon Sentinel/tests/unit/test_sen022_telegram_self_check.py`, env `TESTMON_DATAFILE=.testmondata-validate-sen022`.
  - REL-096: `python -m pytest -q --testmon tests/test_rel096_backup_fleet_state.py tests/test_backup_fleet_databases.py tests/test_backup_sen009.py tests/test_backup_sen022.py`, env `TESTMON_DATAFILE=.testmondata-validate-rel096`.
- **No new dependency:** `requirements-ci.txt` already carries `pytest-testmon>=2.2,<3` (TASK-REL-111), and the workflow installs it. The two direct pytest steps previously ran without `--testmon` only because the flag was never added.
- **Guard compatibility:** the REL-068 contracts guard credits test files NAMED in a PR-triggered workflow pytest invocation — the file lists are unchanged, only the `--testmon` flag is added, so credit is unaffected. A run that selects zero tests still exits 0 (pytest reports "N deselected") — proven in §2 run B.

## 2. Local timing proof — selection working (REL-096 invocation)

Method: scratch copy at `/tmp/muse3-p9-02-proof/` of the 4 REL-096 files + `scripts/backup_fleet_databases.py`, `scripts/check_backup_freshness.py`, `scripts/oracle_db.py` at HEAD `0c09bc7e`, with `tests/conftest.py` + `tests/stub_fleet.py` (conftest needs the full tree, so runs used `--noconftest`; `PYTHONPATH=scripts` for the `oracle_db` import). Venv: Python 3.12.3, pytest 9.2.0, pytest-testmon 2.x (the `>=2.2,<3` bound). Same command and data-file name the workflow will use (`TESTMON_DATAFILE=.testmondata-validate-rel096`). The scratch file was reverted to HEAD after run C2 (md5 `2f4df8d8408fb56b209576eafaef709a` matches HEAD); nothing in the repo tree was modified by the proof runs.

| Run | Change since previous | Result | Time |
|-----|----------------------|--------|------|
| A — cache miss (fresh data file) | — (first run) | **83 passed** | 1.08 s (wall 1.68 s) |
| B — no change | none | **83 deselected**, exit 0 | 0.05 s (wall 0.56 s) |
| C — comment-only change to `test_backup_sen009.py` | 1 comment line appended | **83 deselected**, exit 0 | 0.08 s (wall 0.58 s) |
| C2 — new test added to `test_backup_sen009.py` | 1 new test function | **17 selected / 67 deselected, 17 passed** (all 17 from `test_backup_sen009.py`: its 16 + the new marker) | 0.34 s (wall 0.90 s) |

Reading: the cache-miss run executes everything and records the data file (96 KB); an unchanged re-run deselects everything in 0.05 s; a comment-only change correctly selects nothing (testmon tracks code, not comments); a real change to one file selects exactly that file's tests. Selection working, with timing, on the real gate files.

**Limits (stated, not hidden):** the local proof covers the REL-096 invocation only (83 tests, stdlib-only deps). The regression invocation (`pytest -q --testmon tests`, ~3,700 tests) and the SEN-022 invocation (needs the Sentinel app + httpx/FastAPI) were NOT run locally — the full tree + heavy deps are not on this VM. Their selection is proven by the work PR's own CI runs: the `validate-monorepo` check on the PR's second push will show affected-only selection against the first push's cache. The PR description will carry that CI proof when it lands.

## 3. Remaining slices (not in this checkpoint)

PR-path pytest invocations still without testmon — each is one later slice, same pattern (restore + reset + `--testmon` + per-invocation data file):

- `monorepo-validation.yml` (2 invocations: root `tests` + Futuris suites; VyralX subshell). PR + push-to-main.
- `owner-workflows.yml` (11 pytest refs, PR-only contracts jobs).
- `memora-vector-regression.yml` (1 invocation, PR-only, narrow paths).
- `voice-startup-regressions.yml` (2 pytest refs, PR + push, narrow paths).

## Five states

- Implemented: PARTIAL (slice 1 of 5 workflows: `validate-monorepo.yml` wired; 4 workflows remain)
- Tested: PARTIAL (local timing proof for the REL-096 invocation, §2; CI proof for all three invocations rides the work PR's own runs)
- Merged: NO (checkpoint commit on the branch; work PR opens at completion — one work PR per task, no checkpoint PRs)
- Deployed: n/a
- Production-verified: NO

— Muse 3
