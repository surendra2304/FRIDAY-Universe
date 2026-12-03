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

## Local rehearsal (S2, first-hand — de-risks the probe design)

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

## Live proof — CI run on this PR (to be filled from the Actions logs)

- PR number, head SHA, workflow run id: TBD after filing.
- `test` job, engine invocation: cache restore hit/miss, `testmon:
  cached data present` line, `passed / deselected` counts — TBD.
- `test` job, HTTP invocation (`.testmondata-http`): counts — TBD.
- Per-agent jobs (`test-<agent>`, `TESTMON` env): deselection
  counts — TBD (the probe module is loaded by the `test` job's
  engine suite and by `real_api_server.py`; other agents' suites
  should show their own selection).
- Verdict: TBD — selection actually skips unaffected tests iff at
  least one invocation shows `N deselected` with `N > 0` and all
  selected tests pass.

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
