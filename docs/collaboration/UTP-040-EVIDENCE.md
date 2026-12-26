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
`IntelX/tests/test_utp040_watch_armed_delivered.py` (2 tests, unfiltered
in test-intelx CI): unchanged feed -> armed_waiting, watch ID +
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
