# UTP-093 Evidence — CRM forecast vs time-ordered baseline

Claim: hub #4554 comment 8034679683 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Futuris/futuris/services/baseline_comparison.py` — `compare`:

- model (training mean) and last-observation baseline fit only on
  pre-holdout observations, scored over the same held-out days;
- reports finite sample count, coverage, units and MAE per method;
- insufficient/nonfinite series abstains, no skill claimed;
- worse-than-baseline result reported as worse, never skill.
  Synthetic consent-free counts only; no CRM action.

## Proof

- Probe `docs/collaboration/UTP-093-PROBE.py` (run from `Futuris/`).
- Regression tests `Futuris/tests/test_utp093_baseline_comparison.py`
  (5 tests), wired into explicit test-futuris CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
