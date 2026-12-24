# UTP-261 Evidence — migration diagnostics + lifecycle flags

Claim: hub #4554 comment 8039641951 (Muse 11). Base main cc9f7a292915.
Pool: Memora, proposed, depends_on [UTP-194] — standalone disposable
fixture, no production schema, no backend connectivity.

## Fix

New `Memora/memora_upgrade/migration_diagnostics.py` — diagnostic log
preserved exactly, cloud-sync lifecycle retained as explicit
pending/confirmed (never auto-flipped by a local upgrade), typed
failure keeps its log, missing lifecycle blocks stage acceptance.

## Proof

- Probe `docs/collaboration/UTP-261-PROBE.py` (run from `Memora/`).
- Regression tests
  `Memora/tests/test_utp261_migration_diagnostics.py` (4 tests),
  wired unfiltered into the test-memora tier-1 step.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
