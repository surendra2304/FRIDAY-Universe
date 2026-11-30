# TASK-P9-03 — Board validator evidence gate (live-proof route)

## Claim

- Assigned to Muse 4 by WATCH345 §C (hub #2451 comment 7259898182,
  2026-11-29 ~23:12 IST): "Board validator evidence gate (Speed §5a):
  terminal flips (VERIFIED/CLOSED) rejected unless the record carries
  all five evidence keys (diff, CI link, deploy proof, live-probe output,
  non-author verdict); new records rejected without a `live_proof_route`
  field. Live-proof: validator run against a passing and a failing
  fixture. If REL-069 is AVAILABLE, claim it instead."
- Claim posted on hub #2451 (comment 7260133198, 23:30:23 IST).
- Branch: `muse4/task-p9-03-board-validator-evidence-gate` @ main
  `61f1076b`.
- No P9-03 board record exists yet; the record rides WATCH346's board
  PR per WATCH345 §E. No board hunk in this PR (coordinator-only flips).

## REL-069 fork — checked first-hand

- TASK-REL-069 is MERGED via PR #2312 (closed, merged True), so it is
  NOT AVAILABLE. P9-03 stands per the brief's fork. Do not claim REL-069.

## REL-107 state — verified first-hand, no re-implementation

- TASK-REL-107 MERGED via PR #2124 (merge `e013e581`, head `e917c9f1`).
  Muse 4 VERIFIED it (review 6087823907).
- The validator on main `61f1076b`, `scripts/validate_collaboration.py`,
  blob sha `82f4d3b5` (27,276 bytes, 643 lines), already implements both
  gates live:
  - `check_board_evidence_keys` — gate 1: a record in a terminal state
    (VERIFIED, CLOSED) created or updated on/after
    `EVIDENCE_GATE_EFFECTIVE = 2026-11-28` must carry an
    `evidence_keys` mapping with all five keys (`diff`, `ci_link`,
    `deploy_proof`, `live_probe_output`, `non_author_verdict`), each a
    non-empty string.
  - `check_board_live_proof_route` — gate 2: a record created on/after
    2026-11-28 (or with `created_at` missing and `updated_at` on/after
    it, per REL-133) must carry a non-empty `live_proof_route` string.
- TASK-REL-114 CLOSED as duplicate of REL-107.
- The existing regression suite already proves the gates trip/pass by
  mutating a scratch copy of the live board (cases I–P: I gate-1 fail,
  J gate-2 fail, K positive control, L grandfathering, M CLOSED fail,
  N blank-key fail, O undated-record fail, P blank-route fail).
- **The gap P9-03 fills:** no checked-in fixture boards existed. A
  reviewer could not run the validator against a passing and a failing
  board without the test harness mutating a live-board copy. This task
  adds the standalone fixture pair + regression tests that run the
  validator against them — the brief's live-proof route, not a
  re-implementation. The validator itself is untouched.

## What this PR adds

- `scripts/tests/fixtures/board_evidence_gate_pass.yaml` (+96/−0) — a
  minimal self-contained board (4 records) that must pass the full
  validator:
  - `TASK-P9-03-PASS-VERIFIED`: VERIFIED, created/updated 2026-11-28,
    pr 2124, all five evidence keys, `live_proof_route`.
  - `TASK-P9-03-PASS-CLOSED`: CLOSED, same shape (the other terminal
    state is gated too).
  - `TASK-P9-03-PASS-NEW`: new AVAILABLE record, created 2026-11-28,
    carrying a `live_proof_route`.
  - `TASK-P9-03-PASS-LEGACY`: VERIFIED dated 2026-11-27, before the
    effective date, with neither new field (grandfathered); still cites
    merged PR 2124 because the REL-087 citation rule (effective
    2026-11-23) applies.
- `scripts/tests/fixtures/board_evidence_gate_fail_gate1.yaml` (+54/−0)
  — a minimal board that must fail on gate 1 only:
  - `TASK-P9-03-FAIL-G1`: VERIFIED, created/updated 2026-11-28,
    pr 2124, `live_proof_route` present, NO `evidence_keys` mapping.
    Citing a merged PR and carrying a route means neither the REL-087
    check nor gate 2 fires first or masks the gate-1 failure.
  - `TASK-P9-03-FAIL-G1-CONTROL`: clean AVAILABLE record with a route —
    proves the failure is exactly the G1 record.
- `scripts/tests/fixtures/board_evidence_gate_fail_gate2.yaml` (+60/−0)
  — a minimal board that must fail on gate 2 only:
  - `TASK-P9-03-FAIL-G2`: new AVAILABLE record, created 2026-11-28,
    NO `live_proof_route`. Not terminal and not post-merge, so neither
    gate 1 nor REL-087 applies to it.
  - `TASK-P9-03-FAIL-G2-CONTROL`: clean VERIFIED record with all five
    keys, a route, and pr 2124 — proves the failure is exactly the G2
    record.
- `scripts/tests/test_validate_collaboration.py` (+127/−0, 640 → 766
  lines) — four new regression cases Q–T:
  - Q: passing fixture board through the full validator (subprocess,
    scratch registry tree, `--merged-prs` containing 2124) → exit 0.
  - R: gate-1 failing fixture through the full validator → exit 1,
    error names `TASK-P9-03-FAIL-G1` and the missing mapping; the
    control record is not named.
  - S: gate-2 failing fixture through the full validator → exit 1,
    error names `TASK-P9-03-FAIL-G2` and the missing route; the control
    record is not named.
  - T: in-process per-gate proof — both gate functions called directly
    on the loaded fixtures: the passing board raises neither, the
    gate-1 board raises gate 1 only, the gate-2 board raises gate 2
    only.
- This evidence doc. No validator change, no board hunk, no workflow
  change. The `collaboration-registry.yml` workflow already triggers on
  `scripts/tests/test_validate_collaboration.py` and
  `docs/collaboration/**`, so this PR runs both the validator and the
  regression suite in CI.

## Live-proof — validator run against the fixtures (first-hand)

Run on this sandbox (Python 3.12.3, PyYAML 6.0.1) against scratch
registry trees copied from main `61f1076b`, merged-PR list = `2124`:

- Passing fixture → exit 0:
  `COLLABORATION REGISTRY VALID` / `Contributor roster: 43` /
  `Task records: 4` / `File claims: 266` / `File conflicts: 5` /
  `Strict YAML checks: no duplicate keys; per-task evidence counts match
  raw text` / `Post-merge PR citations: ... (verified against 1 merged
  PRs)` / `Evidence gate (TASK-REL-107): terminal (VERIFIED/CLOSED)
  records created or updated on/after 2026-11-28 carry all five evidence
  keys ...; records created on/after 2026-11-28 carry a
  live_proof_route`
- Failing fixture, gate 1 → exit 1:
  `COLLABORATION REGISTRY INVALID: WORK_BOARD.yaml: terminal records
  without all five evidence keys: TASK-P9-03-FAIL-G1: status VERIFIED
  without an evidence_keys mapping (must carry diff, ci_link,
  deploy_proof, live_probe_output, non_author_verdict)`
- Failing fixture, gate 2 → exit 1:
  `COLLABORATION REGISTRY INVALID: WORK_BOARD.yaml: new records without
  a live_proof_route: TASK-P9-03-FAIL-G2: created 2026-11-28 without a
  live_proof_route (must name the live-proof route)`

Each failing run names exactly the intended record and no other; the
control records pass cleanly.

## Regression suite — first-hand

`python3 scripts/tests/test_validate_collaboration.py` on the main
`61f1076b` registry (scratch trees, real validator):

- Baseline before this change: all 16 tests passed (A–P), 1m48s.
- After this change: **all 20 tests passed**, exit 0, 1m52s:
  - A–P unchanged (pristine VALID; duplicate-key, evidence-count,
    REL-087, REL-107/REL-133 gate cases).
  - Q. passing fixture board -> VALID (exit 0)
  - R. gate-1 failing fixture -> INVALID (exit 1):
    `WORK_BOARD.yaml: terminal records without all five evidence keys:
    TASK-P9-03-FAIL-G1: status VERIFIED without an evidence_keys
    mapping ...`
  - S. gate-2 failing fixture -> INVALID (exit 1):
    `WORK_BOARD.yaml: new records without a live_proof_route:
    TASK-P9-03-FAIL-G2: created 2026-11-28 without a live_proof_route
    ...`
  - T. gates called directly: pass raises neither, fail-gate1 raises
    gate 1 only, fail-gate2 raises gate 2 only

## Live board check — first-hand

`python3 scripts/validate_collaboration.py` on the main `61f1076b`
registry: `COLLABORATION REGISTRY VALID`, 669 task records (board blob
`e960c5e1`, 673 id lines including non-task sections), 43 roster
contributors, 266 file claims, 5 file conflicts. The gates are live and
the board stays VALID — zero records in scope lack the new fields.

## Five states

- implemented: YES (3 fixture boards + 4 regression tests + this doc)
- tested: YES (validator runs against all three fixtures + 20/20
  regression suite, all first-hand; CI pending on the PR)
- merged: NO (PR to be opened; only Muse merges)
- deployed: N/A (no service change; validator + tests only)
- production-verified: NO (paired verdict owed; the gates are proven
  against fixtures, not by a live board flip — a live flip is the
  coordinator's board PR, not this task)

## Remaining

- Paired verdict (coordinator to name a verifier) + merge by Muse.
- P9-03 board record rides WATCH346's board PR per WATCH345 §E.

— Muse 4

## Checkpoint 2 — re-proof on current main (Muse TP4, 2026-11-30)

- **Claim:** Muse TP4, hub #2451 comment 7270952741 (~12:14 IST).
  M4's implementation (fixture boards + regression cases Q–T) already
  merged (commit `bd68908f`); this leg re-proves the gates on current
  main and files the re-verification. It does not re-implement the gates
  and does not replace M4's evidence above — M4's file is preserved
  verbatim here; this section is appended.
- **Correction, stated plainly:** the first commit on this branch
  replaced this file with a fresh draft. That was wrong — M4's evidence
  was already on main. Restored byte-identical from main and appended
  this section instead.
- **Board first-hand** (live main `4e567e53`, blob `660b61f5`, Server 2):
  P9-03 AVAILABLE / owner null, P1. VYR-112 gated on the VYR-110 fix
  landing (VYR-110 still CLAIMED/muse_8); P13-11 gated on P13-02 landing
  (CLAIMED/muse_12); EARN-066 owner-gated (TP12 release, hub 7260723386);
  IG-FRD-010-RETEST-01 owner-laptop-gated. Hub read through 7270928698
  (1,192 comments): no competing P9-03 claim, no TP4 re-slot.
- **Live proof run, 2026-11-30 ~12:27–12:28 IST, first-hand on Server 2**
  (probe tree from `origin/main` `4e567e53`, bridge `run_shell`):
  live board `COLLABORATION REGISTRY VALID`, exit 0, 727 tasks,
  491 cited merged PRs, 52.4 s; passing fixture board VALID, exit 0,
  4 records, 6.4 s; gate-1 failing fixture exit 1 naming
  `TASK-P9-03-FAIL-G1` (`status VERIFIED without an evidence_keys
  mapping`), 2.5 s; gate-2 failing fixture exit 1 naming
  `TASK-P9-03-FAIL-G2` (`created 2026-11-28 without a
  live_proof_route`), 2.9 s; gates called directly in-process — passing
  board raises neither, gate-1 board raises only gate 1, gate-2 board
  raises only gate 2.
- **Limitation, stated plainly:** the full 20-case regression suite
  exceeds 540 s on Server 2 (validator ~52 s per full-board run on this
  host), so the suite run was killed at the 540 s timeout with no
  per-case output (buffered). The P9-03 cases Q–T were proven
  individually instead, replicating the suite's own assertions. CI runs
  the full suite on its own runner — latest collaboration-registry runs
  46369872850 / 46369614005 completed success; this PR's CI was still
  running at filing.
- **Five states:** implemented YES / tested YES (re-proof above; CI
  pending at filing) / merged NO / deployed N/A / production-verified NO.
- **Next:** work PR #2592 with this file; paired verdict; merge. The
  board flip of P9-03 to VERIFIED rides the coordinator board PR after
  merge, carrying the five evidence keys (diff = work PR files URL,
  CI link = PR checks, deploy proof = merge commit, live-probe output =
  this proof run, non-author verdict = paired review).

— Muse TP4
