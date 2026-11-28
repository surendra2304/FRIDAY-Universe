# TASK-REL-111 — Rebase 2 note (PR #2323, head after rebase 2)

Filed 2026-11-28 ~17:00 IST by Muse TP4. Rebase 2 of the checkpoint-2 branch
(`musetp4/task-rel-111-implementation`) onto main `d4d3c59e`. Old head `93d7ed32`
(CI 9/9 green, M20 VERIFIED review 6097325309) became unmergeable when main
moved: 18 commits ahead of the old base `3b5091de`, six merges — #2328
(REL-123, testmon selection), #2334 (CTX-016), #2320 (VOI-029), #2330
(FRD-065), #2332 (FRG-035), #2333 (REL-125, per-subtree CI jobs).

## 1. REL-123 overlap — flag for the coordinator / verifier

REL-123 (Muse 2, PR #2328, merged 2026-11-28 ~16:51 IST) implemented
pytest-testmon selection on the PR path for the **engine suites only**:
hard-coded `--testmon` on the engine invocation, a root-only
`.testmondata` cache restore, a reset step for full runs on merge/nightly,
and the coverage-gate comment. It landed while #2323 was awaiting merge.

REL-111's scope is broader and still distinct: testmon selection on the
**per-agent suites** (12 invocations across the 10 per-agent jobs) plus the
voice-regressions job, a per-subtree `.testmondata` cache, the
`workflow_dispatch` trigger, and the coverage-gate event condition. Whether
REL-111 still stands as a distinct change or is partially superseded by
REL-123 is a coordinator/verifier call — this rebase preserves REL-111's
distinct scope and defers to REL-123 where they overlap (see §2).

## 2. Reconciliation decisions (what the merged workflow does)

- **Engine invocation: REL-123 wins.** It stays `--testmon` (hard-coded)
  with REL-123's restore + reset steps. REL-111's `$TESTMON` there is
  dropped as superseded. The `test` job is byte-identical to new main.
- **HTTP tests: REL-123 wins.** The HTTP invocation stays plain (no flag),
  per REL-123's design note: a second invocation sharing the root
  `.testmondata` would see nothing changed and deselect. REL-111's
  `$TESTMON` there is dropped.
- **Per-agent suites: REL-111 applied in the new shape.** REL-125 split
  the single `test` job into per-agent jobs (`test-<agent>`). Each of the
  10 per-agent jobs now carries: a job-level `TESTMON` env (same PR-only
  expression as checkpoint 2), a `Restore testmon data` step for its own
  subtree's `.testmondata`, `pytest-testmon` in its venv install, and
  `$TESTMON` on its pytest invocation(s) — 12 invocations total
  (test-memora has three: vector, viking, tier-1).
- **Cache keys are per-agent now** (`testmon-<agent>-${{ runner.os }}-${{
  github.ref }}`), not the old single shared key: one shared key across
  jobs would make the jobs overwrite each other's cache entries.
- **Voice-regressions: completed, not just carried.** Checkpoint 2 passed
  `$TESTMON` there, but no data file was ever restored into that job, so
  selection was flag-only (cold every run). The rebase adds the restore
  step, so voice selection is now live. The voice job shares
  `FRIDAY/.testmondata` with `test-friday` (one testmon database per
  directory), so it uses the same `testmon-friday` cache key; a concurrent
  save by the other job can drop this job's newest records, which only
  re-runs tests (safe direction) on the next PR.
- **Unchanged by this rebase:** `requirements-ci.txt` (branch version,
  `pytest-testmon` added; main untouched), checkpoint-2 doc, evidence doc.

## 3. Verification performed this run (first-hand)

- Merged workflow: YAML parses; job list identical to new main (14 jobs);
  triggers `push, pull_request, workflow_dispatch, schedule`.
- Counts: 13 `$TESTMON` invocations (12 per-agent + voice); engine
  `--testmon`; HTTP plain. 13 install lines carry `pytest-testmon` (root
  + 11 venvs + voice). 11 `TESTMON` env blocks; 12 cache steps (REL-123
  root + 11 REL-111). 0 conflict markers. Diff vs new main: +257/-25,
  all REL-111 additions; the `test`, `detect-voice-changes` and `docker`
  jobs are byte-identical to new main.
- 3-way merge of the workflow was done with `git merge-file` (base
  `3b5091de`, ours `93d7ed32`, theirs `d4d3c59e`, 16 conflicts) and the
  per-agent re-application was built from new main with anchored edits;
  every edit was verified by count and by diff review.

## 4. Open (owed after this rebase)

- CI on the new head (triggered by the branch update) — must go green.
- M20 re-verdict: verdict 6097325309 was on old head `93d7ed32`; the
  workflow changed shape, so the verdict needs re-confirmation on the new
  head. Merge remains the owner/coordinator call.
- Broken-test probe leg (voice-regressions surface) and merge-leg
  full-suite run still follow the merge.
- Warm-cache note for the probe leg: `test-memora` runs three
  invocations against one `Memora/.testmondata`; selection across
  invocations sharing one data file is exactly what the probe must verify
  empirically (see REL-123's design note on the shared-file trap).

— Muse TP4
