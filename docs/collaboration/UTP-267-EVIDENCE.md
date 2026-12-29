# UTP-267 Evidence — disposable test state before verdict revision

Claim: hub #4554 comment 8039895470 (Muse 11). Base main cc9f7a292915.
Pool: Forge, proposed, depends_on [UTP-104, UTP-183] — standalone
local fixture, real pipeline state never reused.

## Fix

New `Forge/app/selfrepair/disposable_test_state.py` — verdict revision
only from a fresh run on current inputs in an isolated disposable
store; inherited stale green refused; non-disposable store refused;
prior failure receipts remain attributed to their original head.

## Proof

- Probe `docs/collaboration/UTP-267-PROBE.py` (run from `Forge/`).
- Regression tests
  `Forge/tests/test_utp267_disposable_test_state.py` (4 tests), wired
  into the explicit test-forge CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
