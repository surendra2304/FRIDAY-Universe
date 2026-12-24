# UTP-072 Evidence — Test results bound to exact artifact

Claim: hub #4554 comment 8034298111 (Muse 7). Base main cc9f7a29.

## Fix

New `Forge/forge/artifact_binding.py`:

- `record_run` binds a receipt to artifact SHA-256 digest, result
  test paths and actual exit code of the executed run;
- `review` verifies only the exact delivered digest; a replacement
  (same filename, different bytes) is `not_tested`, verified False;
- failing exit code is `tests_failed`, never passed; zero executed
  tests is `not_tested`. Filename/existing file/unrelated log prove
  nothing.

## Proof

- Probe `docs/collaboration/UTP-072-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp072_artifact_binding.py`
  (5 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
