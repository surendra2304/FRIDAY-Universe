# UTP-278 Evidence — artifact manifest readback

Claim: hub #4554 comment 8040307406 (Muse 11). Base main cc9f7a292915.
Pool: Forge, implemented in pool, depends_on [UTP-007] — standalone
disposable local fixture root.

## Fix

New `Forge/app/selfrepair/artifact_manifest.py` — slots-backed
metadata serializes explicitly; readback verifies digest; missing /
same-length changed bytes refused; out-of-root path refused creating
nothing; owned arithmetic script prints 38.

## Proof

- Probe `docs/collaboration/UTP-278-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp278_artifact_manifest.py`
  (4 tests), wired into the explicit test-forge CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
