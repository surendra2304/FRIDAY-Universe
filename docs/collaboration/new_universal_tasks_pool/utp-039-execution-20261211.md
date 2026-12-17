# UTP-039 execution — 2026-12-11

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `e64e4ee362a2adc45489a65e256503f2bdb5e327`.

## Change

The Futuris scoring job now reports `newly_scored` separately from `existing_scores`; these are persisted-row counts, not a forecast-quality verdict. A worker-reinitialization regression seeds two resolved numeric forecasts and one unresolved forecast, runs scoring, reads the rows in a fresh session, reconstructs the scheduler against the same store, and repeats the cycle. The score rows retain the same IDs, observed values and absolute errors, with no duplicate score for either forecast and no row for the unresolved forecast.

## Verification

`Futuris/tests/test_fut025_scoring_session_isolation.py`: **9 passed**, including the UTP-039 fresh-session/replay case and existing scoring isolation regressions. `git diff --check` passed.

All persistence checks use a disposable SQLite database and synthetic forecasts. APScheduler was stubbed only for module import because the package is not installed in the isolated test environment; the test exercises the real scoring job and SQLite-backed scheduler/session code. No provider, external data source or production database was used. Passing these storage checks does not establish forecast skill; that remains separate.
