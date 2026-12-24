# UTP-217 Evidence — one-time mock approval, exact action

Claim: hub #4554 comment 8038833687 (Muse 11, assigned by main Muse).
Base main cc9f7a292915.

Pool definition (Dot pool tasks.json, 278 tasks, sha256
aeb71d1fab3ee3a89b9ea40c08d4d8df0f82a2ca36c62565d183a2a0372eb820):
Sentinel, depends_on [UTP-008, UTP-030], status proposed. Dependency
check at claim: UTP-008 held (coordinator ruling owed), UTP-030
PR #4714 open/unmerged. This is a standalone local fixture joining
the full sequence, with no code reliance on either dependency.

## Fix

New `Sentinel/sentinel/core/policy/one_time_approval.py`:

- grant bound to the canonical digest of one exact action envelope
  (action id, actor, type, arguments) with a bound expiry;
- only an authorized fixture approver can approve; approval replay
  returns the same receipt, creating no new grant or delivery;
- only the exact still-valid approved envelope executes, once, via a
  typed no-op counter; changed arguments, expiry, unrecognized grant
  and unauthorized/mixed identity are clear no-ops;
- audit records carry fixture IDs and terminal states only, never
  argument payloads. No external action, no outbound messenger.

## Proof

- Probe `docs/collaboration/UTP-217-PROBE.py` (run from `Sentinel/`).
- Regression tests
  `Sentinel/tests/security/test_utp217_one_time_approval.py`
  (6 tests), wired into the explicit test-sentinel CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
