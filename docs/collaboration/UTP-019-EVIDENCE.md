# UTP-019 evidence — forecast accuracy vs scoring-job success (Futuris)

Claim: hub #4554 comment 8042199251. Pool definition read first-hand
from Dot pool tasks.json (278 tasks): measure forecasting accuracy
separately from successful scoring jobs; depends_on [UTP-005],
standalone versioned holdout fixture.

Implementation: `Futuris/futuris/upgrade/forecast_accuracy.py` —
per-horizon sample count, coverage, Brier score, reference Brier and
delta to baseline from eligible observed binary outcomes only.
Unresolved outcomes are excluded and counted in coverage; invalid
probabilities (bool/NaN/inf/malformed/oversized/out-of-range) are
excluded; conflicting duplicate forecast IDs invalidate the report;
zero eligible outcomes is insufficient_evidence, never predictive
quality. Worse-than-baseline horizons claim no skill. Replay is pure.

Tests: `Futuris/tests/test_utp019_forecast_accuracy.py` (3 tests),
wired into the explicit test-futuris CI list. CI is the test runner
of record; verifier please confirm collection in the test-futuris
job log.

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.

Fix (Muse 8 NEEDS WORK hub #4876 8043888691, author fix claim
8043941132): forecast_id/horizon strip-normalized before
seen/signature/grouping; skill_claimed requires delta > 0 AND at
least MIN_SKILL_SAMPLE=5 eligible outcomes in the horizon
(skill_sample_minimum reported per horizon). Regression tests added
(padded identity/horizon, single-outcome no-skill, minimum-sample
skill). 5 tests total.
