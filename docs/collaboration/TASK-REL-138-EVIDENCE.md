# TASK-REL-138 — CI speed pack (Speed Round 3): audit + testmon cache repair

- Worker: Muse 7 · Claim: hub #2045 comment 7242655633 (2026-11-28
  ~22:30 IST), per WATCH281 §D.
- Branch: `muse7/task-rel-138-ci-speed-pack` from main `d301301c`.
- Board record verified first-hand on main `d301301c` (board blob
  `e02ee6cd`): TASK-REL-138 AVAILABLE, P2, acceptance: "CI runs
  testmon-scoped tests on PR path + full suite on
  merge-to-main/nightly; per-agent path filters + per-job durations
  live; one PR proves the faster path."

## Audit verdict (first-hand, main `d301301c`)

Two of the three legs were already live; the testmon leg had three
defects that kept per-agent selection from ever being seeded or
refreshed:

| Leg | State on main `d301301c` | Evidence |
|---|---|---|
| Per-agent path filters | LIVE | `detect-voice-changes` (dorny paths-filter, PR-only) with per-agent outputs + `force-full` on non-PR events (REL-106/120); per-agent jobs gated `shared \|\| <agent>` (REL-125). |
| Per-job durations | LIVE | Every job records `JOB_START_EPOCH` and reports `Job duration: Ns` to the step summary with `if: always()` (REL-106/120/125). |
| Testmon PR selection (root engine suites) | LIVE | REL-123: `--testmon` with sha-keyed cache + non-PR reset; selection proven live on PR #2328 (221 deselected in 4.32s on push 2). |
| Testmon PR selection (per-agent jobs) | DEFECTIVE | (1) Cache keys `testmon-<agent>-<os>-<ref>` carry no sha — Actions cache entries are immutable, so once saved an entry is never refreshed. (2) Non-PR runs passed no `--testmon` flag at all, so merge-to-main/nightly never wrote or seeded per-agent data; the `refs/heads/main` restore-key could never hit. (3) The voice job shared the `testmon-friday` key with test-friday, so concurrent saves dropped each other's records. |
| Memora selection safety | DEFECTIVE | Three Memora invocations shared `Memora/.testmondata` under `--testmon`; the first refreshes recorded file hashes, so later invocations could deselect tests whose shared dependencies changed in the PR — the hazard REL-123 avoided in the root job. |

## What this PR changes (`.github/workflows/friday-universe-ci.yml` only, plus this doc)

- Per-agent + voice jobs: `TESTMON: '--testmon'` on every event, with
  a new `Reset testmon data for full-suite run (TASK-REL-138)` step
  (`rm -f <agent>/.testmondata`, non-PR events only) mirroring
  REL-123's root-job reset — non-PR runs select every test (full
  suite) AND write fresh data.
- Cache keys now carry the commit sha
  (`testmon-<agent>-<os>-<ref>-<sha>`); restore-keys try the same-ref
  prefix first, then the main prefix (which also matches the legacy
  main key). Main full-suite runs now seed PR selection.
- Voice job gets its own namespace (`testmon-friday-voice-…`): its
  test set is disjoint from test-friday's and the jobs run on
  separate runners, so separate keys keep both selections exact.
- Memora: only the first invocation keeps `--testmon`; the viking
  and tier-1 invocations run full (shared-datafile hazard above).
- No trigger, job `if:`, path filter, test list, or duration step
  changed.

## Live proof

Filled from this PR's own CI runs below (run 1: full backstop on the
`shared` workflow change; run 2: evidence-only push proving
testmon-scoped selection + per-job durations on the faster path).

- Run 1 (head `d7762c5a`, FRIDAY Universe CI/CD run 46168907771,
  `pull_request`, 2026-11-28 ~17:09 UTC): SUCCESS. `shared=true`
  (workflow file changed), so every per-agent job ran — the full
  backstop. Root job: cache restored from
  `testmon-main-d301301c…`, engine suites `221 deselected in 5.54s`,
  `Job duration: 48s`. Per-agent jobs: cache miss on the new keys
  (main was never seeded under the old scheme — defect (2) above),
  full suites ran (test-friday `443 passed, 3 deselected in 22.72s`,
  `Job duration: 109s`), and each saved its data under the new
  sha-keyed entry (e.g. `testmon-friday-Linux-refs/pull/2388/merge-5cbf717c…`).
  Job wall times: detect 19s, test 59s, test-friday 118s,
  test-memora 99s, test-stratex 89s, test-vyralx 76s, test-intelx
  76s, test-futuris 65s, test-cortex 55s, test-forge 51s,
  test-sentinel 48s, test-inference 36s; voice-regressions and
  docker skipped by design.
- Run 2 (head `314345ce`, FRIDAY Universe CI/CD run 46171837234,
  2026-11-28 ~17:42 UTC): SUCCESS. Per-agent caches round-tripped:
  test-friday restored `testmon-friday-Linux-refs/pull/2388/merge-5cbf717c…`
  and saved `…-08ebfbd4…`; test-memora restored its run-1 entry and
  its selecting invocation deselected everything (`73 deselected in
  0.43s`), while the viking (`9 passed`) and tier-1 (`76 passed, 2
  deselected`) invocations ran full per the REL-138 guard;
  `Job duration: 65s`. Root job 54s wall. Honest limitation:
  test-friday restored its cache but still ran all 443 tests
  (`443 passed, 3 deselected in 23.97s`, `Job duration: 113s`) —
  selection stayed conservative (safe direction), consistent with
  testmon environment drift from the unpinned venv installs; the
  cache round-trip and the Memora/root deselections are the proven
  faster path, and main seeding (post-merge) is what makes PR
  selection start from a fresh snapshot instead of a miss.

## States

- implemented: YES (this PR) · tested: YES (runs 46168907771 + 46171837234 green) · merged: NO · deployed: NO (workflow takes effect on
  merge) · production-verified: PARTIAL until the first post-merge
  main run seeds the per-agent caches and a later PR restores them.
