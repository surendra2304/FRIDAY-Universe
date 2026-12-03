# TASK-P22-459 — Checkpoint 1: audit of the current testmon wiring + gaps

- **Claim:** WATCH561 §3 (hub #3204 comment 7382655378): Muse TP4 → TASK-P22-459
  (REL: CI test selection, pytest-testmon on PR path). Re-slot from TP11
  (BE 20:26 §3; TP11 branch `musetp11/task-p22-459` @ claim base `873ae1b7`,
  0 commits, no work PR). Answers free post 7382490182.
- **Branch:** `musetp4/task-p22-459` @ live main `81908786`.
- **Board record (live main `81908786`, board #70, read first-hand):**
  status CLAIMED / owner muse_7 (stale line — WATCH561 §0 supersedes it,
  P22-459 → muse_tp4; flip rides board #71), branch null, pr null, P1.
  Acceptance: 'pytest-testmon on the PR path with cached data, full suite
  on merge-to-main/nightly; live proof on a real PR (selection actually
  skips unaffected tests).' Evidence: WATCH547 draft (SPEED ROUND 2 item c;
  pool floor 10).

## Audit — workflow wiring on live main `81908786` (first-hand)

File `.github/workflows/friday-universe-ci.yml`, 1,939 lines. All 12 test
jobs carry BOTH a `Restore testmon data` step (actions/cache, keyed per
job) and a `Reset testmon data for full-suite run` step (`if:
github.event_name != 'pull_request'`, deletes the restored data files):

| job | restore | reset | testmon on PR |
|---|---|---|---|
| test | line 63 | line 80 | `--testmon` literal (engine) + `--testmon` on `.testmondata-http` (HTTP) |
| test-friday | 244 | 257 | `TESTMON: '--testmon'` env, `pytest -q $TESTMON` |
| test-memora | 441 | 457 | `TESTMON` env + literal `--testmon` on `.testmondata-viking` / `.testmondata-tier1` |
| test-cortex | 627 | 640 | `TESTMON` env |
| test-stratex | 767 | 780 | `TESTMON` env |
| test-forge | 927 | 940 | `TESTMON` env |
| test-inference | 1062 | 1075 | `TESTMON` env |
| test-sentinel | 1186 | 1199 | `TESTMON` env |
| test-intelx | 1313 | 1326 | `TESTMON` env |
| test-futuris | 1435 | 1448 | `TESTMON` env |
| test-vyralx | 1551 | 1564 | `TESTMON` env |
| voice-regressions | 1800 | 1811 | `TESTMON` env |

Per-invocation data files (REL-141): `.testmondata`, `.testmondata-http`
(`test` job), `Memora/.testmondata`, `.testmondata-viking`,
`.testmondata-tier1` (`test-memora` job). Cache keys restore from the
same ref, then from `refs/heads/main`, so a PR run restores main's data.

**Finding: no wiring gap remains.** The wiring REL-105/111/123/138/141
built is complete and intact on live main. No workflow change is needed
for this task; a workflow edit would be change for its own sake.

## The actual gap (from TASK-REL-141-EVIDENCE.md, honest)

REL-141 proved the cache-MISS direction (first run on new data files:
full run, 0 deselected) and the merge-to-main full-suite leg (CI run
46283730668 on main head `51a9a1b3`: reset deleted all five data files,
every invocation ran full, 0 deselected). It did NOT prove affected-only
selection on a cache HIT: "a code-touching PR run whose cache restores
and deselects unaffected tests — that is the affected-only selection
proof. It cannot be manufactured from a docs-only run; the next code
PR's run proves it." No code-touching PR has run since the REL-141
merge (every later PR was docs-only, `any_code` false, pytest steps
skipped). **This task delivers that owed proof.**

## Probe design (this PR)

- **Probe change:** `VyralX/app/services/real_content_engine.py` —
  `record_engagement` rejects negative increments (they would drive
  totals negative and leave `audience_score` stale, since the
  `views > 0` guard never fires again). Genuine small fix; no existing
  caller passes negatives (only 3 test calls, all positive).
- **Probe test:** `test_record_engagement_rejects_negative` in
  `TestRealContentEngine` (`tests/test_real_functional_engines.py`,
  same style as the 4 existing tests).
- **Why this module:** `real_content_engine` is loaded by exactly one
  of the 10 engine-test files (`tests/test_real_functional_engines.py`,
  45 tests of 243 collected in the engine invocation). A change to it
  should select that file's tests and deselect the other 9 files'
  tests in the `test` job's engine invocation — the sharpest visible
  selection in the flagship job. (`real_api_server.py` also loads it,
  so the HTTP invocation may select too; measured, not assumed.)
- **Local rehearsal (S2, before filing):** venv + the exact CI engine
  invocation, baseline full run to build `.testmondata`, then the
  change applied and re-run with `--testmon`; deselection counted
  first-hand. CI is the proof of record; the rehearsal only de-risks
  the probe design.
- **Live proof (this PR's CI run):** read the `test` job logs
  first-hand via the Actions logs API — cache restore hit/miss,
  `testmon: cached data present` line, per-invocation
  `passed / deselected` counts — and file them in
  `docs/collaboration/TASK-P22-459-EVIDENCE.md`. The merge-to-main
  full-suite leg is already proven by REL-141 run 46283730668 and is
  re-proven by this PR's own merge run (to be read after merge).
