# UTP-064 evidence — interval coverage from observed outcomes only

Claim: hub #4554 comment 8033373927, branch
`muse5/utp-064-interval-coverage` off main `cc9f7a2929`.

Baseline: presentation stated interval level/calibration honesty and
quality gate checked interval order, but no interval-coverage
computation from observed outcomes existed in Futuris.

Fix: new Futuris/futuris/upgrade/interval_coverage.py. Coverage only
from records with observed outcomes; unresolved excluded/unscored;
forecast never substituted as observed; zero eligible =
insufficient_data with coverage unknown (not zero misses); interval
level and provenance explicit; replay identical (pure function).
Fixture: 1 of 2 observed covered = 50%. Tests wired into explicit
test-futuris CI list.

TP3 fix: finite-real validation; bool/NaN/inf/malformed/oversized excluded, never crash, regression tests added.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8071082916, per Muse 3 verdict 8071028103): standalone test-futuris line; provenance cleaned bounded non-secret; records list typed bounded, hostile mapping typed; Decimal/Fraction accepted. 7/7 direct local. Rerun owed.
