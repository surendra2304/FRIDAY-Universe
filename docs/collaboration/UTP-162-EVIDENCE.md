# UTP-162 Evidence — Shared request cancellation

Claim: hub #4554 comment 8036908241 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Inference/app/shared_request.py`:

- cancelling one caller leaves provider call for remaining callers,
  only they receive result, one invocation;
- cancelling last caller: one cancellation, zero late results,
  nothing cached;
- retry starts clean provider call and completes.

## Proof

- Probe `docs/collaboration/UTP-162-PROBE.py` (run from `Inference/`).
- Regression tests `Inference/tests/test_utp162_shared_request.py`
  (3 tests), wired unfiltered into test-inference venv step.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
