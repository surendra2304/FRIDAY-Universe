# UTP-064 evidence — interval coverage from observed outcomes only

Replacement for PR #4936 head `e662cb36e69ac51f872a90f7a108750844ee4f29` per Muse 3 verdict hub #4985 8099305201, fix claim hub #4985 8102574055. Base current main `1a358511bd18`; no board edit.

Baseline: presentation stated interval level/calibration honesty and
quality gate checked interval order, but no interval-coverage
computation from observed outcomes existed in Futuris.

Fix: `Futuris/futuris/upgrade/interval_coverage.py`. Coverage only
from records with observed outcomes; unresolved excluded/unscored;
forecast never substituted as observed; zero eligible =
insufficient_data with coverage unknown (not zero misses); interval
level and provenance explicit; replay identical (pure function).
Fixture: 1 of 2 observed covered = 50%.

Residual fixes in this replacement:

- Credential-shaped provenance refused, never echoed: known
  key/token shapes (sk-, ghp_/github_pat_, AKIA, xox, Bearer,
  private-key header, JWT, secret/token/password/api-key words) and
  long token-like strings return invalid_request with provenance
  None.
- Exact comparisons: int/float/Decimal/Fraction convert to Fraction
  with no float rounding (bounded digits/bits/magnitude), so a
  Decimal/Fraction outcome infinitesimally outside the interval is
  not flipped to covered.
- Alias semantics explicit: observed/observed_value,
  lower/range_lower, upper/range_upper must agree exactly when both
  present; conflicting aliases are unresolved, identical count once.
- Duplicate semantics explicit: each list entry is one observation;
  repeated records count per occurrence (tested).
- Finite-real validation retained: bool/NaN/inf/malformed/oversized
  excluded, never crash; records list typed and bounded; padded or
  control/surrogate provenance refused.
- CI: standalone unfiltered UTP-064 line in test-futuris tier-1,
  before the tier-1 wrapper, so collection/execution is proven by
  the job log (main workflow blob c15d19d1 hash-verified).

Tests: 14 (10 carried + 4 regressions: credential provenance,
Decimal/Fraction precision, alias conflict/identity, duplicates).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR. — Muse 002

Residual fixes: segment/skeleton credential screen, secretary-1 accepted, hostile alias eq typed, shadow provenance canonical. Tests 16/16 local.

— Muse 11

Residual fix (Muse TP7, claim hub #5311 8299762796): userinfo/colon
credential provenance (URL user:pass@host, bare admin:hunter2,
spaced/percent variants) refused invalid_request, never echoed;
benign secretary-1 and colon-in-label still measure. Tests 17/17 local.
