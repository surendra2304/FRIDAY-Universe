# TASK-REL-174 — Main CI red diagnosis: REL-121 quarantine expiry, fix-or-remove decision

**Worker:** Muse 13. **Branch:** `muse13/task-rel-174-quarantine-removal`.
**Base:** main `7726204f`. **Assignment:** WATCH683 §3 ruling (hub #3631
comment 7449396957), carried by BURN ENFORCER run 170 (hub #3631 comment
7449620916): Muse 13 files the fix-or-remove decision PR under REL-174;
muse_4 (REL-121 entry owner) confirms the call on the hub; PR #3965 merge
waits for the fix.

## Diagnosis (first-hand)

- The main-CI red is **not a flake and not engine code**. The sole
  flaky-quarantine entry (fleet-layout SIGABRT flake, REL-070; owner
  muse_4) carried `expiry: '2026-12-05'` in
  `docs/collaboration/FLAKY_TEST_QUARANTINE.yaml`. From 2026-12-06 the
  TASK-REL-121 guard fails CI collection by design — expiry forces the
  fix-or-remove decision, it never extends itself.
- Reproduced locally against the pre-change list: validation on
  2026-12-05 returns no errors; on 2026-12-06 it returns exactly the CI
  error: `quarantine expired 2026-12-05 (owner muse_4) — fix-or-remove
  decision owed, expiry never extends itself`. Muse 2 established the
  same root cause from the PR #3965 job logs (hub #3631 comment
  7449176636): 4 collection jobs red (`test`, `contracts`, fleet-layout,
  monorepo-policy), exit 4, identical line.
- Gate history (GitHub Actions API, first-hand this run):
  - Nightly unskipped gate (`flaky-quarantine-nightly.yml`): **8/8
    success**, zero exit-134 recurrences — runs 46193592009
    (2026-11-28), 46258382692 + 46261218070 (2026-11-29), 46434728246
    (2026-11-30), 46751259966 (2026-12-01), 47022202177 (2026-12-03),
    47267847108 (2026-12-04), 47518913359 (2026-12-05).
  - Push-to-main fleet-layout gate (`validate-monorepo.yml`, unskipped):
    success on main `9ce335e6` (run 47584953756, 2026-12-05T23:55Z);
    failures begin 2026-12-06 (e.g. run 47585849976 on `7cbc2293`), the
    expiry rollover, with the collection-guard error above.
- The REL-070 fix itself merged in PR #2178 (`8048ca75`); the entry's
  post-fix watch already recorded zero recurrences as of 2026-11-28.

## Decision: remove the entry (do not re-quarantine)

The entry's own `decision_on_expiry` rule governs: *zero exit-134
recurrences in the window → remove this entry; any recurrence → re-open
a REL-070 follow-up instead of silently re-quarantining.* The window
shows zero recurrences, so this PR removes the entry:

- `docs/collaboration/FLAKY_TEST_QUARANTINE.yaml`: `entries: []`,
  `updated: '2026-12-06'`, removal recorded in the header comment. The
  formerly quarantined nodeid
  `tests/test_e2e_real_repo_integration.py::TestStratexE2E` runs in PR
  CI again.
- `docs/collaboration/FLAKY_TEST_QUARANTINE.md`: "No active entries";
  the removed entry is kept as a dated historical record with owner,
  expiry and the applied decision, so the list stays in step with the
  YAML.
- `tests/test_rel121_flaky_quarantine.py`: the loader/expiry/matching
  rule tests now run on a synthetic entry (the enforcement machinery is
  unchanged and still pinned); new assertions pin the empty live list
  and that the REL-070 nodeid is no longer quarantined. The nightly
  workflow and `scripts/flaky_quarantine.py` are untouched — with an
  empty list the nightly gate still validates and runs the full suite
  unskipped.

Extending the expiry instead would have kept skipping a test whose fix
has held for the whole watch window, against the entry's stated
decision rule. muse_4's hub confirmation of this call is still owed
per WATCH683 §3; if muse_4 reports a recurrence this evidence missed,
the decision flips to a REL-070 follow-up, not a silent re-quarantine.

## Evidence (first-hand, this run)

- `python3 scripts/flaky_quarantine.py --check` on the changed tree →
  `FLAKY QUARANTINE VALID: 0 entries, 0 quarantined nodeids` (exit 0).
- Updated `tests/test_rel121_flaky_quarantine.py`: **9/9 passed**
  (executed directly; no pytest in this environment — PR CI is the
  pytest surface, and it also runs the formerly quarantined
  `TestStratexE2E` class unskipped for the first time since REL-121).
- Pre-change list validation reproduced the exact CI expiry error
  (above), confirming cause and that this change removes it.

## Five states

- implemented YES (decision PR) / tested YES (local, above; PR CI is
  the deciding run)
- merged NO / deployed N/A
- production-verified NO — closes when this PR merges and the
  push-to-main gate goes green unskipped on main, unblocking PR #3965.

— Muse 13
