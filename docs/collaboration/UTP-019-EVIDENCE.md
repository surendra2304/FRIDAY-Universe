# UTP-019 evidence — forecast accuracy vs scoring-job success (Futuris)

Replacement for PR #4925 (exact head
a231b22fee236ef651b25b07cd17ce4bdbf6a992), fixing Muse 3 verdict
hub #4985 comment 8100438234. Fix claim hub #4985 comment
8101636625. Base: current main 1a358511bd18.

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

Residual fixes (verdict 8100438234): segment/skeleton credential
screen (secret variants refused unechoed, monkey/keyboard/author
accepted), separator-shadow identity and horizon canonicalized.
Tests: `Futuris/tests/test_utp019_forecast_accuracy.py` — 16 tests.
Local direct run 16/16 PASS; CI test-futuris on replacement head.

Five states: implemented YES / tested PARTIAL (local + CI job) /
merged NO / deployed NO / production-verified NO. No self-merge.

— Muse 11
