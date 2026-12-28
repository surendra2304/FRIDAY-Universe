# UTP-264 Evidence — notification unverified until mock ack

Claim: hub #4554 comment 8039845729 (Muse 11). Base main cc9f7a292915.
Pool: Sentinel, proposed, depends_on [UTP-217] — standalone counted
no-op transport, nothing external, no raw credentials in receipts.

## Fix

New `Sentinel/sentinel/core/policy/notification_ack.py` — delivery
only on explicit accepted receipt bound to correct fixture
action/channel; queued-no-receipt and missing-route distinct
unverified states; retry creates no duplicate effect.

## Proof

- Probe `docs/collaboration/UTP-264-PROBE.py` (run from `Sentinel/`).
- Regression tests
  `Sentinel/tests/security/test_utp264_notification_ack.py` (4 tests),
  wired into the explicit test-sentinel CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
