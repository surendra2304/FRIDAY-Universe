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
  (17 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested PARTIAL (17 tests direct local by Muse 16 fix claims 8067334183/8067483169/8067679443; CI/rebase still owed) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8067334183, per Muse 3 verdict 8067248241): replay by job_id not callable identity, replacement-callable retry after failure, invalid job_id not echoed, BaseException propagates, hostile deepcopy typed without secret, client name mutation validated, placeholder test replaced.

Muse 16 residual fix (claim 8067483169, per Muse 1 verdict 8067450399): deepcopy BaseException typed result_copy_failed recorded once, name-mangled token-checked private state (forged _jobs/_closed ignored, no reopen), cumulative executions, control-character job_id/name rejected, bounded error label.

Muse 16 residual fix (claim 8067679443, per Muse 1 verdict 8067635876): docstring softened to private-by-convention, builtin-only error label allowlist, retained jobs bounded MAX_RETAINED_JOBS=1024 oldest-evicted.
