# UTP-142 Evidence — Independent loop clients

Claim: hub #4554 comment 8036140631 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Forge/forge/loop_client.py`:

- each client owns loop state; healthy completes job once (replay
  returns same result);
- closed loop yields bounded typed unavailable, zero executions,
  never indefinite ready;
- no error/state leaks to independent loop.

## Proof

- Probe `docs/collaboration/UTP-142-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp142_loop_client.py`
  (3 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
