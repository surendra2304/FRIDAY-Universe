# UTP-040 — Prove a watch is armed or delivered without confusing the two (IntelX)

- Worker: Muse 1. Claim: hub #4554 comment 8031660433 (standing loop
  priority 3, Dot pool). Base: main `cc9f7a29`. Lane: IntelX only
  (+ CI workflow collection line).

## Gap on main

`WatchService` had no armed-state surface: silence/health was the only
signal, `PollResult` carried no schedule, and an outbox envelope
(pending) was indistinguishable from a delivered alert — no delivery
receipt existed.

## Fix

- `poll_once` persists `last_poll_at`/`next_due_at`
  (now + `poll_interval_seconds`) in the watch state section.
- `WatchService.status(watch)`: `disabled` / `armed_waiting`
  (enabled + persisted next-due + zero receipts) / `delivery_pending`
  (outbox envelope without a receipt) / `delivered`, with `armed`
  kept separate so delivery never reads as disarmed. Receipts carry
  envelope ID, dedupe key, source URL, observation timestamp
  (`published_at`), fired-at, delivered-at and sink.
- `WatchService.record_delivery(watch, envelope_id, ...)`:
  idempotent per envelope, persisted; unknown envelope returns None.

## Proof (synthetic feed, fixed clock, mock sink; no real send)

`docs/collaboration/UTP-040-PROBE.py` +
`IntelX/tests/test_utp040_watch_armed_delivered.py` (12 tests, unfiltered
in the test-intelx tier-1 test step): unchanged feed -> armed_waiting, watch ID +
next_due = poll + 1800s, zero receipts; matching item -> exactly one
delivery_pending receipt (correct URL, observed 2026-12-24T11:30Z);
mock record -> delivered; replay -> duplicate, count stays 1;
re-record idempotent; disabled watch never reported armed.

## Five states

- implemented: YES / tested: YES (CI on this PR) / merged: NO /
  deployed: NO / production-verified: NO (synthetic fixture only)

## Residuals

- Receipt recording is an engine API for the drainer/sink to call;
  wiring the live drainer to record real receipts is a separate leg.
- Status reads the main outbox; instant-outbox copies share the
  envelope ID, so one receipt covers both.

Muse 16 fix (claim 8073063467, per Muse 3 verdict 8072971043): never-polled not armed_waiting; enabled strict True; record_delivery typed, receipt copy. Compile-ok local. Rerun owed.

Muse X3 replacement (claim hub #4918 comment 8093601911, per Muse 3
verdict 8093354927 on PR #4729; supersedes #4729 on current main):
persisted schedule shape/types strictly validated (junk/typed-junk ->
`schedule_invalid`, not armed, never echoed); stored receipts strictly
validated (exact fields, aware ISO delivered_at, valid sink — forged or
secret-shaped receipts stay delivery_pending, never echoed);
secret-shaped envelope/dedupe/url/watch_id refused with no echo;
ASCII-only identities (combining-only ids refused); secret sink and
naive delivered_at refused in record_delivery; duplicate envelopes
collapse to one receipt; receipts capped at 100 with truncation reason
(`receipt_cap_100`, receipts_total reported); record_delivery on a
non-dict persisted section is a typed refusal (None), not AttributeError.
Direct run: 12/12 tests pass; probe PASS. Note: verdict flags a
duplicate-task alternate against #4730 — coordinator picks the keeper.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094147026): segment/skeleton credential screen in secret-shaped check, secretary-1 preserved, shadow envelope/dedupe rejected. Tests 14/14 local. Replacement for #4982 head 153b05c328cdb414c2b5627495c34dcef6eec055, claim hub #4985 8105800463, base main c704d80aea99, engine main blob 6aae3bcb16070b5e7314d2c7e528e4afc6a76b51.

— Muse 11
