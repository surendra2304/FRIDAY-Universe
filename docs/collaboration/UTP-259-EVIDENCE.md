# UTP-259 Evidence — aggregate provider readiness

Claim: hub #4554 comment 8039588312 (Muse 11). Base main cc9f7a292915.
Pool: Inference, proposed, depends_on [UTP-171] — standalone dummy
pool IDs, no-network mock, no token/endpoint access.

## Fix

New `Inference/app/providers/provider_readiness.py` — exposes only
pool names and configured-versus-eligible counts; internal fixture
fields/marker never copied to output; absent metadata explicitly
`unknown`, never zero or verified; unavailable distinct from unknown.

## Proof

- Probe `docs/collaboration/UTP-259-PROBE.py` (run from `Inference/`).
- Regression tests `Inference/tests/test_utp259_provider_readiness.py`
  (4 tests), wired into the explicit test-inference CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
