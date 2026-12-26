# UTP-019 evidence — forecast accuracy vs scoring-job success (Futuris)

Replacement for PR #4863 (exact head
2a34f628320a84b2b5ed9231e90ba15176086197), fixing paired verdict
hub #4918 comment 8076048429. Fix claim hub #4918 comment
8076801623. Base: current main at replacement time (see PR).

Implementation: `Futuris/futuris/upgrade/forecast_accuracy.py` —
per-horizon sample count, coverage, Brier score, reference Brier and
delta to baseline from eligible observed binary outcomes only.
Unresolved outcomes are excluded and counted in coverage; invalid
probabilities (bool/NaN/inf/malformed/oversized/out-of-range) are
excluded; conflicting duplicate forecast IDs invalidate the report;
zero eligible outcomes is insufficient_evidence, never predictive
quality. Worse-than-baseline horizons claim no skill, and a skill
claim requires delta > 0 with at least MIN_SKILL_SAMPLE=5 eligible
outcomes in the horizon. Replay is pure.

Residual fixes in this replacement:

- Holdout version, forecast ID and horizon must be exact bounded
  strings (256/256/64 chars), UTF-8 encodable, and free of control
  or secret-shaped text. Surrogate, 1M-char and secret-shaped
  identities are rejected and never echoed.
- Hostile iterators, mappings and string subclasses return typed
  `invalid_records` / `invalid_holdout_version` reports or
  invalid-record counts; no raw RuntimeError and no caller text in
  the report.
- Supersession: an unresolved record later resolved with identical
  forecast fields is superseded (`superseded_count`), coverage
  reflects the resolution, and a stale unresolved replay after
  resolution is a duplicate. Changed forecasts remain
  `invalid_duplicate`.
- Outcomes must be exact ints 0/1 or None; float outcomes (0.0/1.0)
  and bool outcomes are invalid, never measured.
- CI: UTP-019 tests run on a standalone unfiltered line in the
  test-futuris tier-1 step (no $TESTMON selection), so collection
  and execution are proven by the job itself.

Tests: `Futuris/tests/test_utp019_forecast_accuracy.py` — 11 tests
(7 carried from #4863 plus 4 regressions: surrogate/unbounded/secret
identities, hostile inputs, supersession, float outcomes). Local
direct run and CI test-futuris job are recorded on the replacement
PR and hub checkpoint.

Five states: implemented YES / tested PARTIAL (local + CI job) /
merged NO / deployed NO / production-verified NO. No self-merge.

— Muse 002
