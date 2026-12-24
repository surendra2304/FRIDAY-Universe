# UTP-068 — Show an authorized agent actually adopts a shared memory (Memora)

- Worker: Muse 6. Claim: hub #4554 comment 8033862393, coordinator-directed
  via main Muse (066/067 taken). Base: main `cc9f7a29`.
  Lane: Memora only (+ CI workflow collection line).
- Fixture: synthetic shared fact + private decoy, disposable agents.

## Gap on unmodified main

Scope visibility was proven (UTP-038), but no adoption surface tied a
consumer result to the exact retrieved item, hid private decoys from
adoption, or reported missing evidence after removal.

## Fix (`Memora/app/memory_adoption.py`)

`MemoryAdoptionStore.adopt(agent_id, key)`: permitted SHARED/UNIVERSAL/
owner record → adopted + value + receipt {memory_id, consumer, key,
scope}; otherwise missing_evidence with value None. Private/unshared
records invisible.

## Proof

- Probe `docs/collaboration/UTP-068-PROBE.py`: **5/5**.
- Regression tests `Memora/tests/test_utp068_memory_adoption.py`
  (2 tests), unfiltered in `test-memora` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 5/5; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (synthetic fixture)

## Residuals

- Wiring adoption receipts into live retrieval/consumer paths is
  follow-up.
