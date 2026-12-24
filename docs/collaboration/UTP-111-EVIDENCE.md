# UTP-111 — Repair a benign fixture without weakening its protected tests (Forge)

- Worker: Muse 6. Claim: hub #4554 comment 8035120271, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Forge only (+ CI line).
- Fixture: broken add() sample, immutable test, known expected result.

## Gap on unmodified main

No repair surface recording protected digests, negative control, and
rejecting protected-test changes while verifying source-only repair.

## Fix (`Forge/app/verification/protected_repair.py`)

repair_fixture: protected change rejected pre-write; digests recorded,
tests run before/after source repair, verified only if before fails,
after passes, digests preserved.

## Proof

- Probe `docs/collaboration/UTP-111-PROBE.py`: **3/3** real pytest runs.
- Regression tests `Forge/tests/test_utp111_protected_repair.py`
  (2 tests), unfiltered in `test-forge` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 3/3; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (local fixture)

## Residuals

- Allowed-path policy beyond protected list is caller responsibility.
