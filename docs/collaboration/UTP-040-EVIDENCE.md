# UTP-040 — Prove a watch is armed or delivered without confusing the two (IntelX)

- Worker: Muse 6. Claim: hub #4554 comment 8031725510, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule.
- Base: main `cc9f7a29`. Lane: IntelX only (+ CI workflow collection line).

## Gap on unmodified main (probe 2/9)

Polling, dedupe, outbox envelopes and the shipper existed, but no status
surface distinguished armed-waiting from delivery-pending from delivered:
silence/health was the only armed evidence, and an outbox envelope could
be read as delivered before any drainer acknowledged it.

## Fix (`IntelX/intelx/watches/engine.py`)

- `poll_once` persists `last_poll_at` in the seen-store section.
- `WatchService.watch_status(watch, now, delivered_envelope_ids)` returns
  watch ID, enabled, poll interval, last poll, next due, and correlated
  delivery receipts (envelope_id, dedupe_key, source URL, observed_at =
  published timestamp, fired_at, per-receipt pending/delivered).
- State: `armed_waiting` (zero receipts) / `delivery_pending` (any
  unacknowledged envelope) / `delivered` (all acknowledged by sink IDs).

## Proof

- Probe `docs/collaboration/UTP-040-PROBE.py` (synthetic feed, fixed
  clock, mock sink): 2/9 on main → **9/9**. Unchanged feed armed with
  next due +1800s and zero receipts; matching item exactly one pending
  receipt with source link + observation time; delivered only after
  sink ack; replay still one receipt.
- Regression test `IntelX/tests/test_utp040_watch_armed_delivered.py`,
  unfiltered in `test-intelx` CI; local run with standing-watches suite
  in PR.

## Five states

- implemented: YES
- tested: YES (probe 9/9; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (synthetic feed/mock sink; no live watch or
  third-party send)

## Residuals

- Delivered set is supplied by the drainer/sink (shipper shipped_ids);
  wiring that set into an HTTP status route is a follow-up surface, the
  state computation itself is proven here.
- Instant-lane sibling outbox duplicates the same envelope_id; receipts
  read the main outbox only, so no double count.
