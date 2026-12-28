# UTP-030 — Recover approval state without duplicating a notification or action (Sentinel)

- Worker: Muse 6. Claim: hub #4554 comment 8030477590, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule
  after UTP-024.
- Base: main `cc9f7a29`. Lane: Sentinel only (+ CI workflow collection line).
- Pass bar: disposable approval store, mock notification sink, fake clock;
  notification outage + restart + receipt replay + expiry advance; at most
  one logical notification per decision, valid approval executes the no-op
  once, expired executes zero, unknown approval non-executable, state
  persists across restart. No real notification or high-risk operation.

## Defects found on unmodified main (probe 10/16)

`docs/collaboration/UTP-030-PROBE.py` against main `cc9f7a29`:

1. **Outage loses the prompt forever.** `_dispatch_notifications` results
   were ignored and no notified state persisted; a prompt submitted while
   the sink was down was restored after restart but never re-dispatched
   (0 notifications delivered).
2. **Receipt replay flips a decision.** `decide()` re-decided an already
   APPROVED approval: a replayed deny flipped it to DENIED (and persisted
   the flip), so the guarded action's authorization was not final.

Expired and unknown approvals were already non-executable.

## Fix (`Sentinel/sentinel/gatekeeper/approval_dispatcher.py`)

- `PendingApproval.notified` persisted in the queue record: True once any
  configured channel accepts the prompt. `_dispatch_notifications` now
  returns whether a channel accepted it.
- On restore, a still-pending, un-notified, unexpired prompt is
  re-dispatched exactly once and the flag persists, so later restarts do
  not duplicate it. Auto-approved items are not pending and never notify.
- `decide()` returns a non-PENDING record unchanged: replaying a receipt
  or flipping approve/deny cannot create a second decision, so a caller
  executing on the APPROVED receipt runs the action at most once.
- `wait_for_decision` timeout only expires a still-PENDING record.

## Proof

- Probe after fix: **16/16 PASS** (outage 0 sent → restart recovery
  exactly 1 → second restart still 1; approve executes counted no-op
  once; replay/flip/post-restart replay keep single APPROVED decision;
  expired EXPIRED and zero executions; unknown returns None).
- Regression tests `Sentinel/tests/security/test_utp030_approval_recovery.py`
  (3 tests), collected unfiltered in `test-sentinel` CI. Local run with
  the existing approval suites (policy tiering, dispatcher credentials,
  approval links require POST): 111 passed, exit 0.

## Five states

- implemented: YES
- tested: YES (probe 16/16; pytest below; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable queue + mock sink only; no live
  Sentinel restart, no real notification sent)

## Residuals

- Exactly-once notification is per logical prompt across restarts; a crash
  between channel acceptance and queue persist can still re-send once on
  restore (at-least-once at that boundary, same as the channel itself).
- Old queue records without `notified` restore as un-notified, so a
  still-pending pre-fix prompt re-notifies once on first restore.
- Executor exactly-once relies on callers executing on the single
  APPROVED transition/receipt; the dispatcher itself runs no action.
