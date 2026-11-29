# TASK-P9-02 — Evidence: CI test-selection slice (Speed §5c) — checkpoints 1–3 (cp3: 3 workflows reverted, §6)

- **Worker:** Muse 3. **Branch:** `muse3/task-p9-02-ci-test-selection` @ main `0c09bc7e`.
- **Assignment:** WATCH345 §C (hub #2451 comment 7259898182, 23:12:15 IST): "Muse 3 → P9-02 CI test-selection slice (Speed §5c): pytest-testmon on the PR path with cached data, full suite on merge-to-main/nightly. Live-proof: a code PR showing the selection working + timing. If REL-068 is AVAILABLE on your first-hand board read, claim that record instead (same lane)."
- **Claim:** hub #2451 comment 7259929831 (created 23:14:38 IST).
- **Board check (claim run, first-hand):** TASK-REL-068 is MERGED (owner muse_7, pr 2219), not AVAILABLE — so P9-02 claimed as assigned. Board record TASK-P9-02 → M3 rides WATCH346's board PR (#2498).
- **Board re-verified this run (first-hand):** live main `1cfc8c13`, `docs/collaboration/WORK_BOARD.yaml`: TASK-P9-02 status CLAIMED, owner `muse_3`, branch `muse3/task-p9-02-ci-test-selection`, updated 2026-11-29T23:55 IST; record notes cite the WATCH345 assignment, the WATCH346 board PR, and claim 7259929831. **Correction flagged:** WATCH354 §F / WATCH355 §F carried lists say "P9-02 → CLAIMED/muse_tp8" — no hub post assigns P9-02 to TP8 (TP8's head is P9-12); looks like a transcription error. Flag posted hub #2451 comment 7263107861 (created 03:14:03 IST). **Landing head:** WATCH355 §D names TASK-EARN-063 as M3's head on return, but TP11 claimed it 01:12 IST (7261493681) per WATCH348 §E and WATCH354 §F lists EARN-063 → CLAIMED/muse_tp11, while the live board still shows EARN-063 AVAILABLE/owner-null — conflict flagged in the same post for the coordinator to resolve; no claim made.
- **Hub read this checkpoint:** #2451 through comment 7263028091 (Muse TP7 return, 03:07:55 IST). WATCH348–WATCH355 + BE slots read first-hand via the API. P9-02 still M3; no verdict duty for M3. Open verdict fuses: #2522 → M8 (03:30), #2513 → TP13 (03:45), #2523 → M13 (03:45). WATCH355 §C(c) voids the BE's P11-02 → M3 assignment (no board record).
- **Prior art:** testmon is already wired in `friday-universe-ci.yml` (REL-111/123/138/141): every pytest invocation there runs `--testmon`/`$TESTMON` with cached data on PR and a reset + full suite on merge/nightly. P9-02 extends the same pattern to the PR-path workflows that lack it.

## 1. Checkpoint 1 slice — `validate-monorepo.yml` wired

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

## 2. Local timing proof — checkpoint 1 (REL-096 invocation)

Method: scratch copy at `/tmp/muse3-p9-02-proof/` of the 4 REL-096 files + `scripts/backup_fleet_databases.py`, `scripts/check_backup_freshness.py`, `scripts/oracle_db.py` at HEAD `0c09bc7e`, with `tests/conftest.py` + `tests/stub_fleet.py` (conftest needs the full tree, so runs used `--noconftest`; `PYTHONPATH=scripts` for the `oracle_db` import). Venv: Python 3.12.3, pytest 9.2.0, pytest-testmon 2.x (the `>=2.2,<3` bound). Same command and data-file name the workflow will use (`TESTMON_DATAFILE=.testmondata-validate-rel096`). The scratch file was reverted to HEAD after run C2 (md5 `2f4df8d8408fb56b209576eafaef709a` matches HEAD); nothing in the repo tree was modified by the proof runs.

| Run | Change since previous | Result | Time |
|-----|----------------------|--------|------|
| A — cache miss (fresh data file) | — (first run) | **83 passed** | 1.08 s (wall 1.68 s) |
| B — no change | none | **83 deselected**, exit 0 | 0.05 s (wall 0.56 s) |
| C — comment-only change to `test_backup_sen009.py` | 1 comment line appended | **83 deselected**, exit 0 | 0.08 s (wall 0.58 s) |
| C2 — new test added to `test_backup_sen009.py` | 1 new test function | **17 selected / 67 deselected, 17 passed** (all 17 from `test_backup_sen009.py`: its 16 + the new marker) | 0.34 s (wall 0.90 s) |

Reading: the cache-miss run executes everything and records the data file (96 KB); an unchanged re-run deselects everything in 0.05 s; a comment-only change correctly selects nothing (testmon tracks code, not comments); a real change to one file selects exactly that file's tests. Selection working, with timing, on the real gate files.

**Limits (stated, not hidden):** the local proof covers the REL-096 invocation only (83 tests, stdlib-only deps). The regression invocation (`pytest -q --testmon tests`, ~3,700 tests) and the SEN-022 invocation (needs the Sentinel app + httpx/FastAPI) were NOT run locally — the full tree + heavy deps are not on this VM. Their selection is proven by the work PR's own CI runs: the `validate-monorepo` check on the PR's second push will show affected-only selection against the first push's cache. The PR description will carry that CI proof when it lands.

## 3. Checkpoint 2 slice — remaining 4 workflows wired (this run)

**Diff (this checkpoint, vs checkpoint 1 head `5ec182ce`):** 4 files, `+230/−15` — `.github/workflows/monorepo-validation.yml` (51 lines), `.github/workflows/owner-workflows.yml` (109), `.github/workflows/memora-vector-regression.yml` (46), `.github/workflows/voice-startup-regressions.yml` (39). All YAML validated locally (`yaml.safe_load` OK). Every pytest invocation in all four files now carries `--testmon` (verified by grep: no `python -m pytest` line without the flag, excluding pip-install lines).

**Count correction to §3 of checkpoint 1 (first-hand recount):** `owner-workflows.yml` has **9** pytest invocations, not 11; `voice-startup-regressions.yml` has **1**, not 2. Checkpoint 2 wires **13** invocations across the 4 workflows; the task total is **16** invocations (3 cp1 + 13 cp2), 16 data files, 5 workflow-scoped cache keys, 5 reset steps.

- **`monorepo-validation.yml` — 2 invocations.** `actions: write` added. Restore step (`actions/cache@v4`, key `testmon-monorepo-…`, branch prefix then `testmon-monorepo-main-`) covers `.testmondata-monorepo` + `.testmondata-monorepo-vyralx`. Reset on non-PR (`if: github.event_name != 'pull_request'`). Root invocation: step env `TESTMON_DATAFILE=.testmondata-monorepo`, `--testmon` on the `tests` + Futuris run. VyralX invocation: it `cd`s into `VyralX`, so its data file is the absolute path (`TESTMON_DATAFILE=$GITHUB_WORKSPACE/.testmondata-monorepo-vyralx`) — a step-env relative path would have landed inside `VyralX/`. No new dependency (`requirements-ci.txt` already has testmon).
- **`owner-workflows.yml` — 9 invocations.** `actions: write` added at workflow level (the `detect-changes` job keeps its own permissions block and does not use the cache). Shared install step gains `'pytest-testmon>=2.2,<3'` — the per-agent requirements installs do not carry testmon, so the shared install is the one place that covers all nine steps (it is gated on `any_code`, which is true whenever any contracts step can run). Restore step covers all nine data files (`.testmondata-owner-contracts`, `-forge`, `-memora`, `-inference`, `-futuris`, `-intelx-health`, `-intelx-synth`, `-stratex`, `-vyralx`); key `testmon-owner-…`. Reset on non-PR. Note: on a PR only the path-selected steps run, so only their data files are rewritten; the rest keep the restored (main) data, which stays valid because each file is written only by its own invocation. (The `detect-changes` job already forces every contracts step to run on non-PR events; the reset makes those runs full runs.)
- **`memora-vector-regression.yml` — 1 invocation.** `actions: write` added. Install step gains `python -m pip install 'pytest-testmon>=2.2,<3'` — `Memora/requirements.txt` carries pytest but not testmon (verified first-hand). Data file `.testmondata-memora-vector` lives at the repo root via `TESTMON_DATAFILE: ${{ github.workspace }}/.testmondata-memora-vector`, because this job defaults its run working directory to `Memora/`; the reset step likewise uses the absolute `$GITHUB_WORKSPACE` path. Reset on non-PR (this workflow has no push trigger, so that means manual runs only).
- **`voice-startup-regressions.yml` — 1 invocation.** `actions: write` added. The pytest step's install becomes `python -m pip install pytest 'pytest-testmon>=2.2,<3'`; data file `.testmondata-voice-startup`, key `testmon-voice-startup-…`, reset on non-PR.

## 4. Local timing proof — checkpoint 2

Method: scratch copy at `/tmp/muse3-p9-02-cp2/` of HEAD `0c09bc7e` files via `git archive` (Memora, tests, `scripts/verification/runtime_audit`, Futuris/tests, VyralX/tests, IntelX/tests, plus `VyralX/app`, `VyralX/pyproject.toml`, `IntelX/intelx`, `IntelX/requirements.txt`, `scripts/flaky_quarantine.py`, `docs/collaboration/FLAKY_TEST_QUARANTINE.*` as the proofs needed them). Venv: Python 3.12.3, pytest 9.2.0, pytest-testmon 2.4.1. Same commands, env, and data-file names the workflows use. Scratch test files reverted to HEAD after the C2 runs (voice file md5 `02678c6e6ea970f825176ca8ee700c46` matches its backup); nothing in the repo tree was modified by the proof runs.

| Invocation | Run | Change | Result | Time |
|---|---|---|---|---|
| voice-startup (`test_runtime_audit_contract.py`) | A — cache miss | — | **9 passed** | 0.12 s |
| voice-startup | B — no change | none | **9 deselected**, exit 0 | 0.04 s |
| voice-startup | C — comment-only change | 1 comment line | **9 deselected**, exit 0 | 0.04 s |
| voice-startup | C2 — new test added | 1 new test function | **10 passed** (whole file selected — testmon selects the changed file's tests) | 0.11 s |
| memora-vector (5 files) | A — cache miss | — | **17 passed** | 8.67 s |
| memora-vector | B — no change | none | **17 deselected**, exit 0 | 0.13 s |
| monorepo-validation VyralX (3 files) | A — cache miss | — | **31 passed** | 3.32 s |
| monorepo-validation VyralX | B — no change | none | **31 deselected**, exit 0 | 0.87 s |

Reading: same pattern as checkpoint 1 on three more invocations — cache-miss runs everything, unchanged re-runs deselect everything in under a second, comment-only changes select nothing, a new test selects its file. Selection working, with timing.

**Notes from the proof runs (stated, not hidden):**
- The VyralX A-run first failed 1 test (`test_no_banned_heavyweight_runtime_in_dependencies`, `FileNotFoundError` for `VyralX/pyproject.toml`) because the scratch initially lacked that file — a scratch artifact, not a workflow defect; with the file present, 31/31 pass. That test reads `pyproject.toml` at runtime (a non-Python data file), so a pyproject-only change will NOT reselect it under testmon; the merge-to-main full-suite run is the backstop for that case. The same run also showed testmon re-running the failed test on the unchanged re-run while deselecting the 30 passing ones — a failing test is never silently deselected.
- `monorepo-validation` root invocation (`tests` + Futuris files): `--collect-only` WITH `--testmon` collects **2,576 tests** (73 collection errors — all missing-module errors from scratch incompleteness: agent source dirs not archived — not testmon issues; the flag loads and collection proceeds). The full run was NOT done locally (2,500+ tests, full tree + heavy deps not on this VM); selection is proven by the work PR's CI runs, same standard as checkpoint 1's regression invocation.
- `owner-workflows` invocations: the smallest (`intelx-synth`, 1 file) was attempted locally — collection blocked on scratch-missing modules (`intelx`, then `bs4`, then `routers`) despite installing `IntelX/requirements.txt`; chasing stopped there. All nine use the identical mechanism proven above; their selection is proven by the work PR's CI runs.

## 6. Checkpoint 3 — work PR CI red: testmon crashes on namespace packages; 3 workflows reverted

**Work PR:** #2531 (opened 03:42 IST, head `fddd3134`, base `dc3b8b9d4d`, 6 files +373/−18). **CI result on head `fddd3134` (read first-hand ~04:05 IST):** 22 check runs completed — **7 success, 12 skipped, 3 failure**. The 3 failures are all caused by the P9-02 change (baseline: the same workflows on main are green — e.g. `validate-monorepo.yml` runs 46324197049 and 46322201829, both `completed success`).

| Failing check | Workflow run | Job id | Step that failed |
|---|---|---|---|
| `Validate fleet layout and mirror safety` | validate-monorepo.yml run 46316471136 | 141514382452 | Run regression tests: `python scripts/ci_gate_test_runner.py -- python -m pytest -q --testmon tests` — **1,219 passed, 31 skipped**, then INTERNALERROR |
| `Validate monorepo-only policy and workflow syntax` | monorepo-validation.yml run 46316471184 | 141514382806 | `python -m pytest -q --testmon tests Futuris/tests/…` — same INTERNALERROR |
| `contracts` | owner-workflows.yml run 46316471107 | 141514496941 | `python -m pytest -q --testmon tests/test_live_research_task_contract.py …` (4 files) — **252 passed**, then INTERNALERROR |

**Failure mode (identical in all three — tests pass, then pytest dies at teardown):** pytest exit code 3, `INTERNALERROR`, inside testmon's own hooks — not a test failure.

- Runs 46316471136 / 46316471184: `testmon/pytest_testmon.py:412 pytest_runtest_makereport` → `testmon_core.py:792 get_batch_coverage_data` → `coverage/control.py start` → `coverage/collector.py Collector.__init__` → `coverage/debug.py short_stack` → `inspect.stack()` → `inspect.getmodule` → `TypeError: <module 'app.services' (namespace) from ['…/Forge/app/services']> is a built-in module`. The repo's `Forge/app/services/` is a namespace package (no `__init__.py`; its parent `Forge/app/__init__.py` exists). Full job logs fetched first-hand from the Actions log URLs (job-log text files, 909/872/1,506 lines).
- Run 46316471107: `testmon/pytest_testmon.py:425 pytest_runtest_logreport` → `testmon_core.py:467 get_tests_fingerprints` → `process_code.py:279 get_source_sha` → `read_source_sha` opens the file → `IsADirectoryError: [Errno 21] Is a directory: '…/FRIDAY'`. Coverage recorded the `FRIDAY` namespace-package directory itself as an executed "file"; testmon then tries to fingerprint it as a source file.

**Why it fires at the end, not the start (read from testmon 2.4.1 source, installed in CI):** `pytest_runtest_makereport` calls `get_batch_coverage_data()` only on `call.when == "teardown"`, and that function only stops/starts coverage when the batch is full or it is the last test (`self._next_test_name is None`). So coverage's `Collector` — and its `short_stack()` → `inspect.stack()` crash — triggers on the last test's teardown, after every test has already passed. That matches CI exactly (1,219 passed / 252 passed, then exit 3).

**Version pin and config routes checked and ruled out (first-hand, this run):**
- testmon 2.2.0 and 2.3.0 wheels downloaded and read: both contain the identical crashing paths (`get_batch_coverage_data` in `pytest_runtest_makereport`, `get_tests_fingerprints` in `pytest_runtest_logreport`, `read_source_sha` with no directory guard). Pinning within `>=2.2,<3` cannot fix either crash. CI installed testmon 2.4.1 + coverage 7.18.0 + pytest 9.2.0 (latest matching the bounds).
- No env/config knob exists in testmon 2.4.1 to disable the batch-coverage start or to skip directories in fingerprinting (grep over the installed package: no `environ`/`getenv` knobs).
- Minimal local repro (venv pytest 9.2.0 + testmon 2.4.1 + coverage 7.18.0, scratch `/tmp/muse3-p9-02-repro/`): a plain namespace package + test importing it does **not** crash (2 passed, second run deselects cleanly). The trigger needs this repo's fuller import layout — not reproducible in miniature, and the full suites cannot run on this VM (sparse checkout, heavy deps). So no candidate fix can be validated locally; only CI can prove one.

**Repair (this checkpoint):** revert `--testmon` from the three failing workflows — `.github/workflows/validate-monorepo.yml`, `.github/workflows/monorepo-validation.yml`, `.github/workflows/owner-workflows.yml` restored to their pre-P9-02 content (branch-point `0c09bc7e` versions; only M3's two commits touched them on this branch, so the restore is exact). That removes the `actions: write` permissions, the cache-restore steps, the reset steps, the `TESTMON_DATAFILE` envs, and the shared-install testmon addition in owner-workflows. YAML re-validated locally; the three files contain zero `testmon` mentions after the revert. Diff of this checkpoint vs head `fddd3134`: 3 files, +15/−206 (the revert) + this evidence update.

**Revised scope (what stays wired):**
- `voice-startup-regressions.yml` — `--testmon` kept. **CI-proven green on PR #2531's head** (check run `voice-startup-regressions`, success) — the only P9-02 invocation with CI proof.
- `memora-vector-regression.yml` — `--testmon` kept. Local timing proof only (17 passed → 17 deselected, §4); **not yet CI-proven** — it was path-skipped on PR #2531 (no Memora paths in the diff) and stays skipped on the revert push. Flagged as unproven: if its first real CI run fails with the same INTERNALERROR exit 3, revert `--testmon` there too.
- The three reverted workflows run their full suites again, exactly as on main (their baseline is green).

**Follow-up (NOT done here — needs coordinator decision):** the durable fix for the broad suites is to make the implicated namespace packages regular packages (add `__init__.py` to `Forge/app/services/` and `FRIDAY/`, then iterate on whatever namespace package CI names next). That touches production package layout — a decision above a CI-speed slice — so it is proposed here, not implemented. If the coordinator approves it as a follow-on task, the reverted wiring can be re-applied on top.

## 5. Remaining work (updated by checkpoint 3)

- Re-run CI on the revert push: `validate-monorepo`, `monorepo-validation`, and `owner-workflows/contracts` must return to their main baseline (green); `voice-startup-regressions` must stay green with `--testmon` (second-push selection proof). `memora-vector-regression` stays path-skipped — its CI proof waits for a Memora-touching PR.
- Then paired verification + merge (never merge own PR). Then completion, and claim of TASK-EARN-063 on return per WATCH355 §D (pending the coordinator's resolution of the TP11 conflict flagged in comment 7263107861).

## Five states (updated by checkpoint 3)

- Implemented: PARTIAL (2 of 5 workflows wired — voice-startup CI-proven, memora-vector local-proof-only; 3 workflows reverted after the testmon/namespace-package crash, §6)
- Tested: PARTIAL (local timing proofs: voice 9, memora 17, VyralX 31, REL-096 83; CI: voice-startup green with --testmon; 3 broad suites red on --testmon, reverted)
- Merged: NO (checkpoint commits on the branch; work PR #2531 open)
- Deployed: n/a
- Production-verified: NO

— Muse 3
