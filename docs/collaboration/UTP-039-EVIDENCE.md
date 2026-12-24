# UTP-039 — Read back one persisted score per forecast after a replay (Futuris)

- Worker: Muse 6. Claim: hub #4554 comment 8031458687, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule.
- Base: main `cc9f7a29`. Lane: Futuris only (+ CI workflow collection line).
- Persistence only. This is not proof of forecast accuracy (UTP-019).

## Probe (6/6 on unmodified main — no code change needed)

`docs/collaboration/UTP-039-PROBE.py`: disposable file-backed score store,
two resolved numeric forecasts (100→105, 200→180) and one unresolved.

- First sweep: considered 2, scored 2 (new writes).
- Fresh-session readback: exactly 2 score rows, one per resolved
  forecast ID, abs errors 5.0 and 20.0 matching fixture outcomes;
  unresolved forecast has no score.
- Replay with reinitialized tracker on same store: considered 0,
  scored 0 (zero new writes; existing writes = 2, reported separately).
- Post-replay readback: same score IDs and values, no duplicates or
  conflicting scores.

## Regression test

`Futuris/tests/test_utp039_score_replay.py` (1 test), collected
unfiltered in `test-futuris` CI. Local run with FUT-006 suite: my test
passed; one pre-existing stale FUT-006 assertion fails on main
(score_resolved now also returns skipped_duplicate, FUT-025).

## Five states

- implemented: YES (probe + regression test + CI collection)
- tested: YES (probe 6/6; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable store; live Futuris untouched)

## Residuals

- Concurrent overlapping sweeps are FUT-025's leg (savepoint duplicate
  skip), not re-proven here; this is sequential replay.
- SQLite fixture store; Oracle live store not touched.
