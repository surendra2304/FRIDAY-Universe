# UTP-182 Evidence — Loop responsiveness

Claim: hub #4554 comment 8037599269 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Forge/forge/loop_responsiveness.py`:

- process_alive separate from responsiveness and dependency state;
- sample count, last/max/p95 vs threshold reported;
- stale/no samples unknown, never healthy.

## Proof

- Probe `docs/collaboration/UTP-182-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp182_loop_responsiveness.py`
  (4 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
