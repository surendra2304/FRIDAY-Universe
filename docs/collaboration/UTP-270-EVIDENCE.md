# UTP-270 Evidence — observed fallback report

Claim: hub #4554 comment 8039993307 (Muse 11). Base main cc9f7a292915.
Pool: Inference, proposed, depends_on [UTP-045, UTP-162] — standalone
offline fake endpoint, no real provider secrets/traffic.

## Fix

New `Inference/app/providers/fallback_report.py` — route/timing/
availability per case as observed; missing completion yields no
compression/budget metric; defaults verified only against exact
config revision; no unavailable comparison claimed.

## Proof

- Probe `docs/collaboration/UTP-270-PROBE.py` (run from `Inference/`).
- Regression tests `Inference/tests/test_utp270_fallback_report.py`
  (4 tests), wired into the explicit test-inference CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
