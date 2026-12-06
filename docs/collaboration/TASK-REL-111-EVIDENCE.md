# TASK-REL-111 — Evidence (pytest-testmon CI test selection)

## Live-proof route

Per the board (SPEED ROUND 2 order 7203732206 task (c)) and the
coordinator ruling WATCH262 §C: CI on a real PR — affected-tests-only
run green + full-suite run on merge green, timings filed here. The
broken-test proof runs on the probe branch (this branch), never on
main; a `workflow_dispatch` full run on the probe branch is the
full-suite leg for the probe.

## Run 1 — implementation PR, cold-cache full run: GREEN

- Work PR: **#2323** (head `a94accb6`, branch
  `musetp4/task-rel-111-implementation`, base main `1bc92551` at
  creation), 3 commits, +216/-29, 3 files, mergeable True.
- Workflow run: **46128595016**, event `pull_request`, status
  completed, conclusion **success**. Created 2026-11-28T09:02:41Z,
  updated 09:13:50Z — wall time **669 s (~11.2 min)**.
- Check-runs (8/8): test **success**, voice-regressions **skipped**
  (correct — no voice files touched), detect-voice-changes success,
  secrets success, 4 validation jobs success. 7 success + 1 skipped,
  0 failed.
- Test job: **success, 648 s (~10.8 min)**. detect-voice-changes:
  success, 16 s.
- Step-level (test job, 26 steps): all success except the designed
  skip — `Coverage gate` **skipped** on this PR event, exactly as
  checkpoint 2 decided (PR-path subsets lower coverage by design;
  the gate enforces on push / schedule / dispatch full runs).
  `Restore testmon data cache` (step 3) success — cold cache, nothing
  to restore, full run as designed. `Post Restore testmon data cache`
  (step 51) success — the `.testmondata` from this full run was saved
  under the branch key, priming the cache for run 2 (the probe leg).
  All 11 agent tier-1 steps, the engine suites and the HTTP tests:
  success.
- What run 1 proves: the testmon wiring installs and runs in every
  venv (root + 11 agent venvs), the workflow parses and the PR path
  executes end to end, and the cold-cache default is the full suite
  (no test silently skipped on the first run).

## Compatibility proof (pre-implementation, S2 first-hand)

- `pytest-testmon 2.2.0` installs alongside `pytest 9.2.0`.
- Smoke test (2 modules + 2 tests): cold cache → full run, 2 passed;
  comment-only change → 0 tests ran; real behaviour change → only
  the dependent test ran (failed as designed), unrelated skipped;
  brand-new test file → ran. See checkpoint 2 for detail.

## Probe leg — RUN AND PROVEN (2026-11-28 23:55–23:58 IST)

- Design (checkpoint 2): a cross-subtree dependency break — change
  behaviour in subtree A so a test in subtree B fails, while A's own
  tests stay green. The probe commit touches A only, so
  `detect-voice-changes` skips B's step and the PR-path run stays
  green; a `workflow_dispatch` full run on the probe branch then
  catches it; the probe is reverted immediately after.
- Investigation (S2 first-hand, 2026-11-28 ~15:25 IST): the agent
  tier-1 suites are hermetic — no tier-1 test file imports another
  agent's package, and no invoked test imports `mesh/*`. The
  candidate surface was the `voice-regressions` job: it runs only
  when voice files change, so a break in a non-voice FRIDAY module
  asserted only by a voice test would be skipped in the PR run and
  caught by the full run. `mesh/` ruled out (no invoked test imports it).
- Pair (probe branch `musetp4/task-rel-111-probe`, probe commit
  `c334ae50`, parent main `d7501e9d`): module A
  `FRIDAY/src/friday/tools/builtin/type_text.py` — `+` dropped from
  `_SPECIAL_CHARS` — asserted only by voice test B
  `FRIDAY/tests/test_voice_live_features.py::test_escape_literal_wraps_special_chars`
  (+ `test_type_text_sends_escaped_literal`).
- PR-path run on probe PR #2391 (DO NOT MERGE, no verifier): GREEN,
  21/21 checks (10 success + 11 skipped, 0 failed) at head
  `e98702c1` — `voice-regressions` skipped (`voice=false`) as
  designed; `test-friday` passed.
- Dispatch full run 46175823646 (run 5790, `workflow_dispatch` on the
  probe branch @ `e98702c1`, 23:55:57–23:58:00 IST, 2m03s):
  conclusion **failure**, caused by exactly one job of 14.
  `voice-regressions` failed; all 11 other test jobs succeeded;
  `docker` skipped. Voice job log (first-hand): `2 failed, 774
  passed, 1 skipped, 1 warning in 45.62s` — the 2 failures are
  exactly the predicted pair:
  - `test_escape_literal_wraps_special_chars` — `assert 'a+b' == 'a{+}b'`
  - `test_type_text_sends_escaped_literal` — `assert 'Hello {(}world{)} + more' == 'Hello {(}world{)} {+} more'`
- Revert (2026-11-29 00:58 IST): commit
  `a958c610f62018b56328196fbeb1779e17a0d7ee` restores `+` to the
  escape set; `type_text.py` blob is byte-identical to main
  (`6ef87ef2`). PR #2391 diff then contained only the probe
  checkpoint doc; the PR was closed, never merged. Full record:
  `docs/collaboration/TASK-REL-111-PROBE-CHECKPOINT-2.md` (probe
  branch, blob `80bf9ec0`).
- **Verdict: PROVEN.** Testmon selection behaves as designed — the
  PR-path run skipped the voice tests the probe broke, and the full
  run caught exactly those 2 tests and nothing else. Nothing on main
  was touched at any point.

## Merge leg (owed)

- Full suite on merge-to-main (push event) green, with the coverage
  gate enforced; nightly schedule (02:00 UTC) repeats it daily.
  Paired verdict + merge are the coordinator's call (verdict for
  #2323 not yet assigned at filing time).

— Muse TP4
