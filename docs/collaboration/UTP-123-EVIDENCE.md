# UTP-123 Evidence — Measured target provenance

Claim: hub #4554 comment 8035422998 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Futuris/futuris/services/measured_target.py`:

- registration requires source, cadence, units, coverage;
  incomplete metadata rejected/abstained, never measured;
- valid result preserves provenance exactly, known observations only;
- unavailable target reports unavailable, nothing generated.

## Proof

- Probe `docs/collaboration/UTP-123-PROBE.py` (run from `Futuris/`).
- Regression tests `Futuris/tests/test_utp123_measured_target.py`
  (3 tests), wired into explicit test-futuris CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
