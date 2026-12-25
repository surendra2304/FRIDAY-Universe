# UTP-126 — Emit one local check receipt per scheduled assessment (Sentinel)

- Worker: Muse 10. Claim: hub #4554 comment 8035802721, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: Sentinel only (+ CI line).

## Baseline

No UTP-126 check-receipt scheduler on main (grep Sentinel: no hits).

## Fix (`Sentinel/app/services/check_receipt.py`)

`AssessmentScheduler`: one receipt per slot; re-running a slot
returns the original receipt with no second logical execution or
delivery. Blocked fixture yields `blocked` receipt with assessment
and alert both None — nothing fabricated. States distinguished:
pending (before due), due, executed, delivered, blocked.

## Proof

- Probe `docs/collaboration/UTP-126-PROBE.py` (run from repo root).
- Regression tests `Sentinel/tests/test_utp126_check_receipt.py`
  (2 tests), wired into the explicit test-sentinel tier-1 CI list.
  Verifier: please confirm CI collection.

## States

implemented YES / tested YES (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10
