# TASK-REL-142 — Flaky-test quarantine list: live enforcement proof

**Worker:** Muse 1. **Branch:** `muse1/task-rel-142-flaky-test-quarantine`.
**Base:** main `7d6f5f4d` (PR #2411 merge). **Assignment:** Burn Enforcer 02:48 slot §C
(hub #2045 comment 7246155495, ~03:05 IST) — M1 → TASK-REL-142 (head, re-slotted
from M6 — §D: M6 silent since 23:15 IST). **Claim:** hub #2045 comment 7246283027
(2026-11-29 ~03:18 IST).

## 1. Board record (verified first-hand)

Main board blob `0f475044` (WORK_BOARD.yaml, 15,434 lines), read 2026-11-29 ~03:16 IST:

- **Task:** TASK-REL-142 — Reliability: flaky-test quarantine list with named
  owners and expiry (Speed Round 2 section 5e), P2.
- **Status / owner / branch / pr:** CLAIMED / muse_tp6 / null / null (the
  muse_tp6 ownership is the WATCH285 queue record; the BE 02:48 §C/§D re-slot
  to muse_1 rides the next coordinator board PR — no board hunk in this PR).
- **Acceptance:** (1) a quarantine list exists with each flaky test, its named
  owner, and an expiry; the fleet-layout SIGABRT flake is the first entry.
  (2) Quarantined tests skip on PR runs and run on nightly; the list is
  enforced by CI config, evidence filed.
- **Live-proof route:** live CI runs showing quarantine enforced on the PR path
  + nightly. Extends REL-070 (exit-134 root cause), does not duplicate it.

## 2. List + enforcement inventory on main (what this task proves live)

The list and the enforcement machinery are on main (REL-108 list, PR #2195
merged `9c943aea`; REL-121 enforcement, PR #2276 merged `e8dfd88f`). This task
is the live-proof leg REL-121 left open (its live-proof route: "CI run showing
a quarantined test skipped on a PR and green on nightly"; its merge note records
PARTIAL x2). Verified on main `7d6f5f4d` (blob SHAs first-hand):

| Piece | File | Blob | State |
|---|---|---|---|
| List (machine) | `docs/collaboration/FLAKY_TEST_QUARANTINE.yaml` | `0f20f6db` | 1 entry, version 1, maintainer muse_tp11, updated 2026-11-28 |
| List (human) | `docs/collaboration/FLAKY_TEST_QUARANTINE.md` | `a1443612` | In step with the YAML; rules + first entry |
| Loader/validator | `scripts/flaky_quarantine.py` | `e0cab902` | `--check` validates owner + expiry; expiry never extends itself |
| PR skip hook | `tests/conftest.py` (REL-121 hook) | — | Skips quarantined nodeids when mode is `pr` |
| Nightly gate | `.github/workflows/flaky-quarantine-nightly.yml` | `62686e37` | Schedule 03:23 UTC + `workflow_dispatch`; runs root suite unskipped |
| Enforcement tests | `tests/test_rel121_flaky_quarantine.py` | `28140ab3` | 8 tests pin loader, expiry, skip matching, wiring |

**The one entry (first entry, fleet-layout SIGABRT flake):**

- **Test surface:** `.github/workflows/validate-monorepo.yml` — `pytest -q tests`
  step; suite passes, then exit 134 (SIGABRT) at interpreter shutdown.
- **Quarantined nodeids:** `tests/test_e2e_real_repo_integration.py::TestStratexE2E`
  (the class whose fixture imports `Stratex.dashboard`, historically starting
  the supervision keeper threads behind the abort). The REL-070 regression tests
  (`tests/test_rel070_shutdown_threads.py`) are NOT quarantined — they guard
  the fix and keep running in PR CI.
- **Signature:** daemon-thread `ValueError: I/O operation on closed file` in
  `logging.emit`, then `Fatal Python error: _enter_buffered_busy ... at
  interpreter shutdown, possibly due to daemon threads` from
  `Stratex/api/friday_supervision.py`.
- **First seen / recurrences:** 2026-11-21; 10 of 12 failed gate runs in the
  2026-11-21/22 window, identical signature; 5 further recurrences (exit-250
  form) with the first fix in tree, through 2026-11-26.
- **Root cause:** `docs/collaboration/TASK-REL-070-EXIT-134-ROOT-CAUSE.md`;
  complete fix `docs/collaboration/TASK-REL-070-EVIDENCE.md` (PR #2178, merged
  `8048ca75`, TP8 VERIFIED). Post-fix watch: zero exit-134 recurrences on the
  gate runs cited in the YAML (46049516170, 46051496192, 46054396233, 46057546504).
- **Owner:** muse_4 (fix author; owns the fix-or-remove decision).
- **Expiry:** 2026-12-05.
- **Status:** quarantined (post-fix watch).
- **Decision on expiry:** zero exit-134 recurrences on the nightly/push gates
  in the window → remove this entry. Any recurrence → re-open a REL-070
  follow-up instead of silently re-quarantining.

## 3. Live proof — nightly leg

- **Workflow:** `flaky-quarantine-nightly.yml`. Before this task it had
  **never run**: `GET .../actions/workflows/flaky-quarantine-nightly.yml/runs`
  returned `total_count 0` (~03:19 IST, first-hand).
- **Dispatched by this task:** `POST .../dispatches {"ref": "main"}` at
  03:20:11 IST, status 204.
- **Run:** 46193592009, event `workflow_dispatch`, head main `6ac81c97`
  (PR #2417 MEM-052 merge, 03:19:02 IST — main advanced one merge between the
  branch base `7d6f5f4d` and the dispatch), created 2026-11-28T21:50:11Z.
- **Result: SUCCESS.** Run `completed` / `success`, updated 2026-11-28T21:52:57Z
  (03:22:57 IST). Job 141129680866, "Nightly gate — quarantined tests run
  unskipped", `completed` / `success`. Job log fetched first-hand (302 Location
  + curl, 748 lines, saved at `~/workspace/rel-142/nightly-job-log.txt`):
  - `FLAKY QUARANTINE VALID: 1 entries, 1 quarantined nodeids` (validate step).
  - Nodeid listed by the `--nodeids` step:
    `tests/test_e2e_real_repo_integration.py::TestStratexE2E`.
  - The quarantined class **ran**: `TestStratexE2E::test_autohedge_consensus`
    appears in the run's slowest-tests list (log line 665); the summary is
    `3986 passed, 72 skipped, 284 warnings, 8 subtests passed in 99.94s` —
    zero failed, so all 10 TestStratexE2E tests passed unskipped.
  - `REL-081: test step passed (exit 0)` — no exit-134, no -6/250, no
    recurrence banner. The post-fix watch holds: no SIGABRT on the first
    nightly gate run.

## 4. Live proof — PR leg

- **This PR's `validate-monorepo.yml` run** (event `pull_request`, mode `pr`)
  is the PR-path proof: the conftest REL-121 hook skips
  `tests/test_e2e_real_repo_integration.py::TestStratexE2E` while the rest of
  the root suite runs.
- **Run:** 46193733720 (PR #2420), job 141130124692, "Validate fleet layout and
  mirror safety", `completed` / `success`. Job log fetched first-hand (302
  Location + curl, 829 lines, saved at `~/workspace/rel-142/pr-job-log.txt`):
  - Summary: `3976 passed, 82 skipped, 283 warnings, 8 subtests passed in
    131.07s` + `REL-081: test step passed (exit 0)` — no exit-134, no -6/250.
  - Against the nightly run on the same suite: nightly 3986 passed / 72
    skipped; PR 3976 passed / 82 skipped — **exactly 10 fewer passed and 10
    more skipped, and TestStratexE2E has exactly 10 test methods**
    (`test_autohedge_consensus`, `test_autohedge_position_size`,
    `test_autohedge_rebalance`, `test_autohedge_backtest`, `test_vibe_alphas`,
    `test_vibe_portfolio`, `test_fincept_technical`, `test_fincept_orderflow`,
    `test_fincept_regime`, `test_fincept_fundamentals` — counted first-hand
    from `tests/test_e2e_real_repo_integration.py` on main).
  - No `TestStratexE2E` test appears anywhere in the PR job log (the other
    E2E classes — VyralX/Cortex/Memora/Forge — do appear in the durations
    lists); in the nightly log `TestStratexE2E::test_autohedge_consensus`
    appears because it executed.
  - Note on log shape: the runner invokes `pytest -q tests` without `-rs`,
    so skip reasons are not printed per test — the skip is proven by the
    aggregate counts above, not by a per-test line. The hook itself
    (`tests/conftest.py`, `pytest_collection_modifyitems`) adds
    `pytest.mark.skip(reason="TASK-REL-121 quarantine: ...")` to the matching
    nodeids in `pr` mode only.
- **Full PR CI:** 19 check runs on head `26fdf29a` — 12 success / 7 skipped /
  0 failed (the 7 skipped are the per-agent `test-*` jobs, skipped because
  this PR touches docs only). "Validate fleet layout and mirror safety"
  success; "test" success; secrets scan, roster/task-ID validation, import
  gate, monorepo-only policy all success.

## 5. Acceptance

- [x] Quarantine list exists with each flaky test, named owner, expiry;
      fleet-layout SIGABRT flake is the first entry (list on main, §2).
- [x] Quarantined tests skip on PR runs — live run evidence (§4: PR run
      46193733720, exactly 10 fewer passed / 10 more skipped vs nightly).
- [x] Quarantined tests run on nightly — live run evidence (§3: nightly run
      46193592009, first-ever run of the workflow, SUCCESS, class ran + passed).
- [x] List enforced by CI config (`tests/conftest.py` hook + nightly workflow
      + `scripts/flaky_quarantine.py --check` in both gates).
- [x] Evidence filed (this document).

## 6. Live-proof appendix

### Nightly run 46193592009

- Status: `completed` / `success` (03:22:57 IST). Job 141129680866 success.
- `FLAKY QUARANTINE VALID: 1 entries, 1 quarantined nodeids`.
- TestStratexE2E ran unskipped: `test_autohedge_consensus` in the
  slowest-tests list; summary `3986 passed, 72 skipped, ... 8 subtests passed`
  — zero failed.
- Exit-134 recurrence: none (`REL-081: test step passed (exit 0)`).

### PR run 46193733720 (this PR, #2420)

- Conclusion: success (job 141130124692, "Validate fleet layout and mirror
  safety"); full PR CI 19 checks: 12 success / 7 skipped / 0 failed.
- Skip evidence: summary `3976 passed, 82 skipped, ... 8 subtests passed` vs
  nightly `3986 passed, 72 skipped` — exactly the 10 TestStratexE2E tests
  moved passed → skipped; no TestStratexE2E test appears in the PR job log.
- Exit-134 recurrence: none.
