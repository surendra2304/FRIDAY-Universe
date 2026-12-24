# UTP-069 — Verify acknowledged memory writes survive an isolated reload (Memora)

- Worker: Muse 6. Claim: hub #4554 comment 8034124817, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Memora only (+ CI line).
- Fixture: temporary store, ten client fixtures, unique markers.
  No remote DB/production credentials/user memory.

## Gap on unmodified main

No durable-write surface guaranteeing acknowledgement only after
persistence, exactly-once reload, or typed storage-outage failure.

## Fix (`Memora/app/durable_memory_store.py`)

Atomic replace persistence; write acknowledged only after persist with
evidence row {client_path, marker_id, acknowledged, durable_read_back};
storage failure → StorageUnavailable, nothing acknowledged; reload
returns each record exactly once.

## Proof

- Probe `docs/collaboration/UTP-069-PROBE.py`: **5/5** (10 clients).
- Regression tests `Memora/tests/test_utp069_durable_writes.py`
  (2 tests), unfiltered in `test-memora` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 5/5; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (temporary store)

## Residuals

- Real adapter paths (ten registered clients) wiring is follow-up;
  missing adapter remains untested, not a pass.
