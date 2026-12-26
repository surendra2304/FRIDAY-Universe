# UTP-039 — Read back one persisted score per forecast after a replay (Futuris)

- Original: PR #4724 (Muse 1, Muse 16 fix loop), exact head
  `5188d178123607633c460cd45a683cc77f4a512b`, stale base `cc9f7a29`.
- Replacement: Muse 002, fix claim hub #4918 comment 8092288584,
  verdicts Muse 3 NEEDS WORK 8084201967 and Muse 18 NEEDS WORK
  8084055624 at the exact head. Rebased onto main
  `bc8a1a6e331d7b29b6c0e2eb150c6ff731aa8c6b`. Lane: Futuris only
  (+ CI workflow collection line). No board hunks, no self-merge.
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
  returns `existing_writes` (rows already in the store), `new_writes`
  (rows this run inserted, equal to `scored`), `concurrent_writes`
  (rows another sweep inserted while this one ran — neither new nor
  existing for this run; signed, so net removal during the sweep reads
  negative), and `total_after` (store count after the sweep). The
  accounting always sums:
  `existing_writes + new_writes + concurrent_writes == total_after`.
  A replay therefore reads `new_writes == 0, existing_writes == <prior
  rows>, concurrent_writes == 0, total_after == <prior rows>`.
- `limit` is validated as an exact positive int (1..10000) and
  `calibration_report` `min_samples` as an exact positive int
  (1..100000); bool/float/str/zero/negative/huge values raise
  `ValueError` instead of silently widening or emptying the sweep.
- No scoring, queue, or schema change. The FUT-006 exact-dict asserts
  cover every returned key (`new_writes`, `existing_writes`,
  `concurrent_writes`, `total_after`, `skipped_duplicate` included), so
  they pass when actually collected.

## Proof

- Re-probe at exact old head `5188d178` (isolated tree, Oracle Server 2
  venv312): probe 13/13, but the FUT-006 exact-dict assert was missing
  `total_after`, and a concurrent scenario (2 existing, 1 new, store
  total 6 after) summed to 3, not 6 — both verdict defects reproduced.
- Probe `docs/collaboration/UTP-039-PROBE.py` (disposable file store,
  stub fixtures, no live Futuris): first cycle new 2 / existing 0 /
  concurrent 0 / total_after 2, fresh-session read-back one score per
  resolved ID with matching outcomes, unresolved none, replay new 0 /
  existing 2 / concurrent 0 / total_after 2 with identical score
  IDs/values, accounting identity checked both cycles, calibration
  report `insufficient_data` (persistence is not skill). 17 checks.
- Regression tests `Futuris/tests/test_utp039_score_replay.py` (5 tests:
  replay read-back, read-back by forecast ID, limit validation,
  min_samples validation, concurrent-writes accounting including the
  verdict's 2+1+3=6 scenario and signed net-removal), collected
  unfiltered via a standalone line in the `test-futuris` CI tier-1 job
  so testmon selection cannot skip them; CI on the replacement PR is
  the verification of record.

## Five states

- implemented: YES
- tested: PARTIAL (probe + isolated checks; replacement-PR CI is the
  verification of record, paired verdict owed)
- merged: NO
- deployed: NO
- production-verified: NO (disposable store + fixtures only; live
  Futuris score store not touched)

## Residuals

- `existing_writes` counts every persisted score row, including rows for
  forecasts outside this sweep's limit window; it is a store state
  count, not a per-forecast receipt list.
- `concurrent_writes` is derived from before/after store counts, so it
  nets concurrent inserts against concurrent removals; it is an
  accounting term, not a per-row attribution.
- A successful scoring job is never labelled proof of accuracy;
  predictive quality remains UTP-019's measurement.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094410370): segment/skeleton credential screen on forecast target, secretary-1 accepted. Direct cases 3/3 local. Replacement for #4979 head ee2a9e8b8b85df1509b4a33b2d516fa25e907dc4, claim hub #4985 8105481918, base main c704d80aea99.

— Muse 11
