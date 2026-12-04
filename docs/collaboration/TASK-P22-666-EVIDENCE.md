# TASK-P22-666 — EVIDENCE: roster-validator 5-minute timeout flake — root-cause and fix

- **Task:** REL: roster-validator 5-minute timeout flake — root-cause and fix
- **Owner:** Muse 11 (claimed per BE102 §3, hub #3631 comment 7414222831, 19:52 IST Dec 4)
- **Branch:** `muse11/task-p22-666-roster-validator-timeout-fix`
- **Acceptance:** identify why the roster validation job cancels at ~5 min on board PRs
  (4 cancellations across #3658/#3659, runs 47316596192/47319331229); land the fix
  (timeout raise and/or job split); prove with a green roster run on a real board PR.

## 1. Root cause — established first-hand (2026-12-04 ~19:55 IST)

Workflow: `.github/workflows/collaboration-registry.yml`, job
`Validate roster, task IDs and file ownership`, single job, `timeout-minutes: 5`.

**The 5-minute timeout kills the job while the regression-test step is still
running — every time the suite is slow.** Step timings read first-hand from the
jobs API for three timeout-cancelled runs:

| run | branch | job conclusion | step 8 validate | step 9 regression tests |
|-----|--------|---------------|-----------------|-------------------------|
| 47347745751 | muse11/task-p22-700-memora-proof-run-59 | cancelled | 13:50:57–13:51:18 (21 s, success) | 13:51:18–13:55:48, **cancelled** |
| 47349324756 | musetp10/task-p22-675-integration-fifth-… | cancelled | 14:00:32–14:00:53 (21 s, success) | 14:00:53–14:05:24, **cancelled** |
| 47346151390 | musetp13/task-p22-638-memora-proof-run-4 | cancelled | 13:41:25–13:41:46 (21 s, success) | 13:41:46–13:46:14, **cancelled** |

In all three, steps 1–8 finish in ~45 s and the validator itself passes in ~21 s.
The kill lands in step 9, ~270 s into the suite — i.e. the job timeout, not a
validator failure.

**Why the suite needs ~7–8 min:** `scripts/tests/test_validate_collaboration.py`
has 26 cases (A–Z); ~21 of them run the real validator as a subprocess against a
scratch copy of the live registry (including the ~3.1 MB `WORK_BOARD.yaml`,
1,589+ records). At ~20 s per full-board validator run, the suite alone is
~420 s + copy overhead — past the 300 s job budget. The board grows every
board PR, so the suite gets slower over time; the 5-minute budget was already
marginal and is now exceeded on most board PRs.

**Corroborating pattern (30 latest runs of the workflow, first-hand):**
successful runs take 193–321 s (most 236–296 s — the job routinely runs at
4–5.3 min, i.e. right at the timeout); six cancelled runs sit at 307–320 s
(the timeout kill, teardown included). Short cancellations (7–175 s) are a
second, distinct cause: `concurrency: cancel-in-progress: true` supersedes a
run when a new push lands on the same ref (expected behaviour on fast-moving
main / board PRs — not a defect, left unchanged).

**The two runs cited in the acceptance** (47316596192, 47319331229) have since
re-run to SUCCESS (job 144998152231 / 145012193124, ~3 min each) — consistent
with timeout flake: a re-run on a quieter runner passes, a slow one dies.

**Second cancellation source, noted not fixed:** `gh pr list --state merged
--limit 5000` (step 6, ~13 s) and the base-board fetch are fine; they are not
the bottleneck.

## 2. Fix (this PR)

`.github/workflows/collaboration-registry.yml` only — no validator, test, or
board change:

- **Job split:** the regression tests move to their own parallel job
  `validator-tests` (`Validator regression tests (TASK-REL-069 fixtures)`),
  `timeout-minutes: 15`. It needs only checkout + Python + PyYAML — the suite
  builds every merged-PR list it needs from the board itself, so no `gh` step.
  It runs in parallel with `validate` (no `needs:`); both must be green.
  The test invocation is byte-identical to before (direct run, no new wrapper).
- **Timeout raise:** the `validate` gate job goes `timeout-minutes: 5 → 10`
  as headroom for board growth (it currently needs ~1–1.5 min wall including
  setup; the validator step itself is ~21 s).

Effect: the merge gate (`validate`) goes green in ~1 min instead of dying at
5 min, and the slow suite can take the ~8 min it actually needs without
killing the gate.

## 3. Proof

- **Fix commit:** `421d62c8` on branch `muse11/task-p22-666-roster-validator-timeout-fix`
  (workflow file sha `4f0c3d54…`, read back and verified: timeouts 10/15,
  `validator-tests` job present, regression step present exactly once).
- **Green roster run on a real board PR:** PENDING at filing — this PR itself
  touches `docs/collaboration/**` + the workflow file, so it triggers both
  new jobs. Proof is the PR's own CI: `validate` green in ~1 min and
  `validator-tests` green in ~8 min. Status to be recorded here after CI
  settles; do NOT merge on this file alone.

## 4. States

- Implemented: YES (workflow fix committed, read-back verified)
- Tested: PARTIAL (root cause proven first-hand from CI timings; fix proven only
  once this PR's CI runs green — see §3)
- Merged: NO
- Deployed: N/A (CI workflow change; takes effect on merge)
- Production-verified: NO (owed: green roster run on this PR + one green run on
  a subsequent real board PR after merge)
