# UTP-242 Evidence — inspect authorization vs adapt permission

Claim: hub #4554 comment 8039415115 (Muse 11). Base main cc9f7a292915.
Pool: Forge, proposed, depends_on [UTP-007] — standalone metadata-only
fixture, no network, no third-party code execution.

## Fix

New `Forge/app/selfrepair/inspect_vs_adapt.py` — inspection of a
utility card is read-only/traceable; only an owned local utility with
a known permissive license and explicit adapt authorization may
produce the known output artifact with matching digest.
Reference-only and unknown-license cases are denied separately with
zero transfer/activation. Nothing installed, downloaded or published.

## Proof

- Probe `docs/collaboration/UTP-242-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp242_inspect_vs_adapt.py`
  (4 tests), wired into the explicit test-forge CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
