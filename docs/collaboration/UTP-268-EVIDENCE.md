# UTP-268 Evidence — context fit before model choice

Claim: hub #4554 comment 8039947253 (Muse 11). Base main cc9f7a292915.
Pool: Inference, proposed, depends_on [UTP-018, UTP-044] — standalone
fake catalog, no production credentials/models.

## Fix

New `Inference/app/providers/context_fit.py` — fit checked before
health; healthy undersized model never chosen; no silent truncation;
typed `no_fit` distinct from `capacity_unavailable`; recovery selects
again.

## Proof

- Probe `docs/collaboration/UTP-268-PROBE.py` (run from `Inference/`).
- Regression tests `Inference/tests/test_utp268_context_fit.py`
  (4 tests), wired into the explicit test-inference CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
