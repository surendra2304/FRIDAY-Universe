# UTP-166 — Deliver one syndicated finding to right subscriber without erasing provenance (IntelX)

- Worker: Muse 10. Claim: hub #4554 comment 8036984965, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: IntelX only (+ CI line).

## Baseline

No UTP-166 syndicated-delivery module on main.

## Fix (`IntelX/intelx/agents/syndicated_finding.py`)

`SyndicatedDelivery`: only topic subscribers receive a copy; each
copy has a distinct traceable copy id + tenant while retaining the
same upstream/persisted finding ids and provenance. Re-delivery is
idempotent. Outbox holds exactly one ack receipt per distinct
finding per tenant; a non-subscriber tenant gets zero copies and
cannot ack another tenant's copy (zero receipts).

## Proof

- Probe `docs/collaboration/UTP-166-PROBE.py` (run from IntelX/).
- Regression tests `IntelX/tests/test_utp166_syndicated_finding.py`
  (2 tests), unfiltered in test-intelx CI. Verifier: confirm collection.

## States

implemented YES / tested YES (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10
