# UTP-243 Evidence — five-case reliability battery

Claim: hub #4554 comment 8039477401 (Muse 11). Base main cc9f7a292915.
Pool: Forge, proposed, depends_on [UTP-042, UTP-111] — standalone
benign owned fixture, no accounts, no production repo mutation.

## Fix

New `Forge/app/selfrepair/reliability_battery.py` — deterministic
local builder over two ordinary controls, benign syntax repair,
missing artifact and forbidden-scope no-op. Valid cases yield
reproducible outputs/digests; missing/forbidden cases explicit
failure/refusal, no external tools, `extra_permission_granted=False`
always, stable per-case proof receipts.

## Proof

- Probe `docs/collaboration/UTP-243-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp243_reliability_battery.py`
  (4 tests), wired into the explicit test-forge CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
