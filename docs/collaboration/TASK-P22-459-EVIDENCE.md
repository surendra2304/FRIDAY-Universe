# TASK-P22-459 — Evidence

- **Claim:** WATCH561 §3 (hub #3204 comment 7382655378): Muse TP4 →
  TASK-P22-459 (REL: CI test selection, pytest-testmon on PR path).
  Re-slot from TP11 (BE 20:26 §3). Branch `musetp4/task-p22-459` @
  live main `81908786`.
- **Task:** Reliability — CI test selection: pytest-testmon on the PR
  path with cached data, full suite on merge-to-main/nightly
  (Speed Round 2 section 5c). Acceptance: PR-path CI runs
  pytest-testmon (affected tests only) with cached data;
  merge-to-main and nightly run the full suite; a PR run + a main
  run prove both paths, evidence filed.
- **Checkpoint 1:** `docs/collaboration/TASK-P22-459-CHECKPOINT-1.md`
  (audit of the current wiring + gaps).
- **Work PR:** #3493 OPEN, head `c6309896`, base main `81908786`,
  mergeable True, mergeable_state clean. CI workflow run 47152817627
  completed success (12 jobs success + 2 skipped); all other
  workflows on the head success (Import Gate, Secret Scanning,
  Collaboration Registry, Monorepo x2, Contracts).

## Change (this PR)

- `VyralX/app/services/real_content_engine.py` — `record_engagement`
  now rejects negative increments (`ValueError`). Negative increments
  would drive the totals negative and leave `audience_score` stale
  (the `views > 0` guard never fires again). No existing caller
  passes negatives (only 3 test calls, all positive).
- `tests/test_real_functional_engines.py` — new test
  `test_record_engagement_rejects_negative` in
  `TestRealContentEngine` (same style as the 4 existing tests).
- No workflow change: the audit (checkpoint 1) found the testmon
  wiring complete on live main — all 12 test jobs carry Restore +
  Reset steps and `--testmon` / `$TESTMON`.

## Local rehearsal (S2, first-hand — de-risked the probe design)

Venv with the exact CI dependency list
(`fastapi uvicorn httpx pydantic pytest pytest-cov pytest-testmon
requests numpy scipy matplotlib pandas ruff`); the exact CI engine
invocation minus `--cov` (coverage is orthogonal to selection, and
`--cov` made the S2 run >10 min; the CI run below carries `--cov`).

Two-file slice — `tests/test_real_functional_engines.py` (45 tests)
+ `tests/test_real_cross_agent_integration.py` (10 tests):

- **Baseline (unmodified code, `--testmon`, no `.testmondata`):**
  `53 passed in 14.09s`, EXIT=0 (cache miss → full run, safe
  direction).
- **Selection re-run (after the probe change, same command):**
  `44 passed, 10 deselected in 11.09s`, EXIT=0.
- **Per-test proof:** 0 PASSED/FAILED/ERROR lines from
  `test_real_cross_agent_integration.py` — all 10 of its tests were
  deselected (it never imports the changed module). The new test
  `test_record_engagement_rejects_negative` PASSED. The 44 passed are
  the functional file's 43 existing tests + the 1 new test.
- **Third run (no further change):** `54 deselected in 2.28s` —
  testmon sees nothing changed and selects nothing, as documented.
  (That is the same mechanism; it is not the proof run.)

## Live proof — CI run 47152817627 on PR #3493 (read first-hand from the Actions logs API)

Source: job logs read first-hand via the Actions logs API
(`actions/jobs/{id}/logs`). The API returns the log tail (earlier
characters omitted); every figure below is quoted from the returned
tail.

### `test` job (144419198330) — completed success

- **Cache restore: HIT.** `testmon: cached data present - running
  affected tests only` (engine invocation). Post-job: `Cache saved
  with key: testmon-3493/merge-958b0dd525db4e6db69242993003eb726a0ea372`.
- **Engine invocation:** `testmon: changed files:
  tests/test_real_functional_engines.py, unchanged files: 54` →
  `collected 241 items / 197 deselected / 44 selected` →
  **`44 passed, 197 deselected in 7.39s`**, step passed (exit 0).
  The 44 selected are the functional file's tests; the other 9
  engine files' tests were all deselected.
- **HTTP invocation** (`TESTMON_DATAFILE=.testmondata-http`):
  `testmon: cached HTTP data present - running affected tests only`
  → `changed files: 0, unchanged files: 5` → `collected 45 items /
  45 deselected / 0 selected` → **`45 deselected in 0.17s`**, step
  passed (exit 0). The HTTP tests do not import the changed module
  (the server loads it in a separate process), so none ran — correct
  selection, not a skip.
- **Observation (honest, not a problem):** testmon's `changed
  files:` line names only the changed test file, not the changed
  source module — the same reporting appears in the local rehearsal
  (`changed files: tests/test_real_functional_engines.py, unchanged
  files: 12`), where the deselection was verified per-test. The
  selection numbers themselves are unambiguous.

### `test-memora` job (144419198504) — completed success

- Viking invocation: **`9 deselected, 1 warning in 0.12s`**.
- Tier-1 invocation (`TESTMON_DATAFILE=.testmondata-tier1`):
  **`78 deselected, 1 warning in 0.18s`** (76 tests + the 2
  pre-existing explicit `--deselect`s). Both steps passed (exit 0).
  Cache saved under the PR key. Memora tests do not import the
  changed VyralX module, so all deselected — correct.

### `test-friday` job (144419198320) — completed success

- **`490 passed, 3 deselected in 17.26s`**, step passed (exit 0).
  The 3 deselected are the pre-existing explicit `--deselect`s
  named in the workflow comment. The collection line sits in the
  clipped portion of this job's log, so whether testmon deselected
  further there is not established from this read — not claimed.

### `test-vyralx` job (144419198968) — completed success

- Step passed (exit 0); `TESTMON: --testmon` env in effect; cache
  saved under the PR key. Its per-invocation collection line sits
  in the clipped portion of this job's log and was not re-read —
  not claimed. (The changed module is a VyralX module, so its
  tests are the selected side here.)

### Verdict on the live proof: PASSED

On a real PR, with cached data restored, testmon selected only the
affected tests and skipped the unaffected ones: **197 deselected in
the engine invocation, 45 in the HTTP invocation, 9 + 78 in
test-memora** — all selected tests passed, all jobs green. This is
the affected-only selection proof REL-141 left owed.

## Full-suite leg (merge-to-main / nightly)

- Already proven by REL-141: CI run 46283730668 on main head
  `51a9a1b3` — the reset step deleted all five data files and every
  invocation ran full (0 deselected). Cited, not re-proven here.
- This PR's own merge-to-main run: to be read after merge (run id
  TBD) — the reset step must again delete the data and run full.

## Files

- `VyralX/app/services/real_content_engine.py` (probe fix, +5)
- `tests/test_real_functional_engines.py` (probe test, +10)
- `docs/collaboration/TASK-P22-459-CHECKPOINT-1.md`
- `docs/collaboration/TASK-P22-459-EVIDENCE.md` (this file)
- No board hunk (board flip rides the coordinator board PR).
