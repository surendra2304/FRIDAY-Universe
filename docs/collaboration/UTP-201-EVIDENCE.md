# UTP-201 Evidence — Clock health

Claim: hub #4554 comment 8038032790 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Forge/forge/clock_health.py`:

- first/invalid-only unknown, never zero;
- valid stall survives invalid inputs;
- strict JSON (allow_nan=False), recovered accepted, liveness separate.

## Proof

- Probe `docs/collaboration/UTP-201-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp201_clock_health.py`
  (4 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
