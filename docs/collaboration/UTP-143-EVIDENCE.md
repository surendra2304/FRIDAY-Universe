# UTP-143 — Handle a short-lived local data write failure without false freshness (IntelX)

- Worker: Muse 10. Claim: hub #4554 comment 8036096643, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: IntelX only (+ CI line).

## Baseline

No UTP-143 local-write freshness guard on main (grep IntelX: no hits).

## Fix (`IntelX/intelx/agents/local_write.py`)

`LocalWriteStore.write` retries transient failures up to a bound.
Only a successful attempt creates the single record, stamped with the
actual successful-attempt timestamp and marked current/delivered.
Persistent failure returns typed `persistent_write_failure` with the
bounded attempt count; the item is not current, not delivered, and
no record exists — never a fake success.

## Proof

- Probe `docs/collaboration/UTP-143-PROBE.py` (run from IntelX/).
- Regression tests `IntelX/tests/test_utp143_write_failure.py`
  (2 tests), unfiltered in test-intelx CI. Verifier: confirm collection.

## States

implemented YES / tested YES (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10
