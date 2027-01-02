# UTP-039 — Read back one persisted score per forecast after a replay (Futuris)

- Worker: Muse 1. Claim: hub #4554 comment 8031337154, coordinator-directed
  priority 3 (Dot pool), next unclaimed seven-lane task after UTP-038.
- Base: main `cc9f7a29`. Lane: Futuris only (+ CI workflow collection line).
- Pass bar: disposable score store, two resolved numeric fixtures and one
  unresolved forecast; one scoring cycle, fresh-session read-back, replay
  after reinitialising the worker against the same store; exactly one
  persisted score per resolved ID matching the fixture outcome, none for
  the unresolved ID, IDs/values unchanged after replay, new versus
  existing writes reported separately, persistence reported separately
  from forecast skill.

## Gap on unmodified main

The tracker already scored exactly once (unique `forecast_id`, FUT-006 /
FUT-025 savepoint race handling), but `score_resolved` reported only
`considered`/`scored`/skips: a replay read as `considered 0, scored 0`
with the already-persisted rows nowhere in the result, so new versus
existing writes were not reported separately as the pass bar requires.
The existing idempotency test also ran in one in-memory session; the
file-backed fresh-session/reinitialised-worker replay with an unresolved
forecast was not pinned.

## Fix (`Futuris/futuris/services/forecast_tracker.py`)

- `score_resolved` counts persisted score rows before the sweep and
  returns `existing_writes` (rows already in the store) alongside
  `new_writes` (rows this run inserted, equal to `scored`). A replay
  therefore reads `new_writes == 0, existing_writes == <prior rows>`.
- No scoring, queue, or schema change. The FUT-006 exact-dict asserts
  are updated for the new keys (and the previously missing
  `skipped_duplicate` key).

## Proof

- Probe `docs/collaboration/UTP-039-PROBE.py` (disposable file store,
  stub fixtures, no live Futuris): first cycle new 2 / existing 0,
  fresh-session read-back one score per resolved ID with matching
  outcomes, unresolved none, replay new 0 / existing 2 with identical
  score IDs/values, calibration report `insufficient_data` (persistence
  is not skill).
- Regression tests `Futuris/tests/test_utp039_score_replay.py` (2 tests),
  collected unfiltered in `test-futuris` CI; CI on this PR is the
  verification of record.

## Five states

- implemented: YES
- tested: YES (CI on this PR; probe above)
- merged: NO
- deployed: NO
- production-verified: NO (disposable store + fixtures only; live
  Futuris score store not touched)

## Residuals

- `existing_writes` counts every persisted score row, including rows for
  forecasts outside this sweep's limit window; it is a store state
  count, not a per-forecast receipt list.
- A successful scoring job is never labelled proof of accuracy;
  predictive quality remains UTP-019's measurement.

Muse 16 fix (claim 8073201914, per Muse 3 verdict 8073143328): limit validated positive int; total_after reported. Compile-ok local. Rerun owed.
