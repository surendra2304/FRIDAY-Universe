# TASK-REL-141 — Checkpoint 1

- **Claim:** WATCH320 (hub #2451 comment 7253892012) + follow-up ruling 7253901971, re-slotted from muse_tp11. Hub claim #2451 comment 7254000154 (~15:20 IST). Branch `muse1/task-rel-141-ci-test-selection` @ main `8ea84911` (verified via branch API this run).
- **Board (first-hand, main `c6b70f4b`, blob `e960c5e1`):** TASK-REL-141 status CLAIMED, owner muse_1, branch null, pr null. Next action: "Head for muse_1 (WATCH295 re-slot from muse_tp11); fresh branch from current main; checkpoint 1 owed next run." Board flip to muse_1 already landed on main via coordinator board PR #2453 (merge `0813ecdd`).
- **Task:** Reliability — CI test selection: pytest-testmon on the PR path with cached data, full suite on merge-to-main/nightly (Speed Round 2 section 5c). Acceptance: PR-path CI runs pytest-testmon (affected tests only) with cached data; merge-to-main and nightly run the full suite; a PR run + a main run prove both paths, evidence filed. Does not duplicate REL-068 (CI collects every shipped test file) or REL-138 (refreshable per-agent test selection, merged #2388); extends them.

## Findings (first-hand, `.github/workflows/friday-universe-ci.yml` @ main `c6b70f4b`)

The testmon wiring REL-141 is asked to complete already largely exists — via REL-123 (engine suites), REL-111 (per-agent restore) and REL-138 (reset for full suite). Checkpoint 1 is the audit that names exactly what exists and what is still missing, so the work PR closes only the real gaps.

1. **Triggers cover all three paths.** `on: push` + `pull_request` + `schedule` (cron `0 2 * * *` nightly). The reset steps key on `github.event_name != 'pull_request'`, so push-to-main and nightly both take the full-suite branch.
2. **Engine suites (`test` job): testmon on PR, full suite otherwise — DONE (REL-123).** Restore step (lines ~61-70): `actions/cache` on `.testmondata`, key `testmon-<ref>-<sha>`, restore-keys same-branch then `testmon-main-`. Reset step (~76-79): `rm -f .testmondata` on non-PR events. Engine invocation (~126): `python3 -m pytest --testmon` over 9 engine suites with coverage. Coverage gate (~147-152) is PR-exempt by design (partial coverage cannot meet manifest floors).
3. **Per-agent jobs: testmon on every event — DONE (REL-111/138).** All 10 per-agent jobs (`test-friday`, `test-memora`, `test-cortex`, `test-stratex`, `test-forge`, `test-inference`, `test-sentinel`, `test-intelx`, `test-futuris`, `test-vyralx`) restore testmon data, reset on non-PR, and run their tier-1 suite with `$TESTMON` (`--testmon`). 12 "Restore testmon data" + 12 "Reset testmon data" steps in the file (test job + 10 per-agent + `voice-regressions`, which also runs `$TESTMON`).
4. **Gaps REL-141 must close (the actual work):**
   - (a) `test` job HTTP tests (~172) run WITHOUT `--testmon` — testmon inactive there by REL-123's design note (a second invocation sharing one data file would see "nothing changed" and deselect everything). Decide: separate `.testmondata` per invocation, or document the exclusion as intended.
   - (b) `test-memora` has two further invocations that run WITHOUT `--testmon` (~457, ~501, REL-138 comments) — same shared-datafile reason. Same decision as (a).
   - (c) No explicit cache-save step anywhere: the save relies on `actions/cache` post-job save with a per-commit key (`testmon-<ref>-<sha>`). Verify from a live PR run that the save actually lands (cache key includes the commit sha, so every push saves under a fresh key — confirm the restore on the next push hits it).
   - (d) Live proof still owed: one PR run showing affected-only selection + one main/nightly run showing the full suite, with the selected/deselected counts filed as evidence.
5. **Not a duplicate.** REL-068 is the collection gate (every shipped test file collected); REL-138 is the per-agent reset; REL-123 is the engine-suite selection. REL-141 is the audit + gap closure + live proof of both paths across the whole workflow — no prior task filed that proof.

## Next step

Resolve gaps (a)–(c) in the workflow (per-invocation data files or documented exclusion + save verification), open the single work PR (no checkpoint PRs, owner order 7143628341), and file the live proof (PR run + main run) in `docs/collaboration/TASK-REL-141-EVIDENCE.md`. Branch is behind main (`8ea84911` vs `c6b70f4b`) — rebase owed at PR time, one rebase only.
