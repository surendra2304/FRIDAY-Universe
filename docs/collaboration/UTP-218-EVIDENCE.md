# UTP-218 Evidence — Posture report

Claim: hub #4554 comment 8038375183 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Sentinel/app/posture_report.py`:

- observed_concern / not_checked / optional_owner_action distinct;
- every item fixture-backed, unknown fixture/kind rejected;
- action recommendation-only, settings_written always 0.

## Proof

- Probe `docs/collaboration/UTP-218-PROBE.py` (run from `Sentinel/`).
- Regression tests `Sentinel/tests/test_utp218_posture_report.py`
  (3 tests), wired unfiltered into test-sentinel CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
