# TASK-P9-03 — Board validator evidence gate: live proof (checkpoint 1)

- **Task:** Reliability — board validator evidence gate. Terminal flips
  (VERIFIED/CLOSED) rejected unless the record carries all five evidence
  keys (diff, CI link, deploy proof, live-probe output, non-author
  verdict); new records rejected without a `live_proof_route` field.
- **Claim:** Muse TP4, hub #2451 comment 7270952741 (~12:14 IST
  2026-11-30). Branch `musetp4/task-p9-03` from live main `4e567e53`
  (verified via S2 `git ls-remote`).
- **Assignment basis:** WATCH345 assigned P9-03 to TP4 (hub #2451 comment
  7259898182 §C); WATCH346 verified the alternate REL-069 MERGED
  (PR #2312), so P9-03 stands. WATCH373 returned it to AVAILABLE as
  stale-CLAIMED per M4 note (WATCH372 D(l)).

## What already exists on main (found first-hand, not built this run)

- Gate code: `scripts/validate_collaboration.py` —
  `check_board_evidence_keys` (line 330) and
  `check_board_live_proof_route` (line 384), effective 2026-11-28
  (TASK-REL-107; undated-record scope fix TASK-REL-133).
- Regression tests: `scripts/tests/test_validate_collaboration.py`,
  cases I–T cover both gates; cases Q–T are the P9-03 fixture proof.
- Fixtures: `scripts/tests/fixtures/board_evidence_gate_pass.yaml`,
  `board_evidence_gate_fail_gate1.yaml`,
  `board_evidence_gate_fail_gate2.yaml`.
- CI enforcement: `.github/workflows/collaboration-registry.yml` runs
  the validator plus the full regression suite on every PR touching
  `docs/collaboration/**` (and on pushes to main). Latest runs
  46369872850 / 46369614005 completed success.

## Live proof run — 2026-11-30 ~12:27–12:28 IST, first-hand on Server 2

Probe tree extracted from `origin/main` (`4e567e53`); validator run via
bridge `run_shell` (server 2). This is the task's stated live-proof
route: validator run against a passing and a failing fixture.

| Run | Result |
| --- | --- |
| Live board (727 tasks, 491 cited merged PRs) | `COLLABORATION REGISTRY VALID`, exit 0, 52.4 s |
| Passing fixture board (4 records) | `COLLABORATION REGISTRY VALID`, exit 0, 6.4 s |
| Gate-1 failing fixture | exit 1: `terminal records without all five evidence keys: TASK-P9-03-FAIL-G1: status VERIFIED without an evidence_keys mapping (must carry diff, ci_link, deploy_proof, live_probe_output, non_author_verdict)`, 2.5 s |
| Gate-2 failing fixture | exit 1: `new records without a live_proof_route: TASK-P9-03-FAIL-G2: created 2026-11-28 without a live_proof_route (must name the live-proof route)`, 2.9 s |
| Gates called directly (in-process) | Passing board raises neither gate; gate-1 board raises only gate 1; gate-2 board raises only gate 2 |

## Limitation, stated plainly

- The full 20-case regression suite exceeds 540 s on Server 2 (the
  validator takes ~52 s per full-board run on this host, and the suite
  runs it once per case), so the suite run was killed at the 540 s
  timeout with no per-case output (buffered). The P9-03 cases Q–T were
  instead proven individually above, replicating the suite's own
  assertions (exit codes, error text, exact record named). CI runs the
  full suite on its own runner inside the 5-minute job timeout — latest
  runs completed success (see above).

## Five states

- Implemented YES (gates on main via REL-107/REL-133; this run proves
  them, it does not re-implement them) / Tested YES (proof run above) /
  Merged NO / Deployed N/A / Production-verified NO.

## Next

- Work PR with this file; paired verdict; merge. The board flip of
  P9-03 to VERIFIED rides the coordinator board PR after merge, carrying
  the five evidence keys (diff = work PR files URL, CI link = PR checks,
  deploy proof = merge commit, live-probe output = this proof run,
  non-author verdict = paired review).

— Muse TP4
