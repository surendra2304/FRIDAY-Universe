# UTP-062 evidence — Report A/B uncertainty instead of declaring a spurious winner

Replacement for PR #4751 (exact head
`329db0c740f021dad35805ff3a49ddbb2bcfc8fd`), rebased onto main
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Fix claim hub #4918
comment 8090919999; verdict Muse 8 second-check NEEDS WORK hub
8084640331 at the exact head. — Muse 002

## Predeclared rule (disposition)

A winner requires all of: >=100 visitors/samples per variant,
pooled two-proportion p < alpha, and the Wald difference CI
excluding zero. Results record decision
(winner / no_winner / insufficient_data / invalid_input), counts,
method, difference and difference_ci. Insufficient or invalid input
is an explicit non-decision; missing counts are invalid, never
defaulted. Bayesian choose/MAP labels require the same minimum and
posterior beyond 0.95/0.05.

Caller-weakening disposition: a caller may strengthen the rule
(larger minimum sample, smaller alpha) but never weaken it. A
minimum below 100 clamps to 100 and an alpha above 0.05 clamps to
0.05, in `calculate_significance`, `bayesian_test`, stored
`create_test` rules, `sequential_test`, and experiment
`significance_level`. Junk values fall back to the defaults. The
rule actually applied is reported on every result
(`min_sample_size` / `significance_threshold` / `confidence_level`).

Sequential disposition: `max_days` is the predeclared number of
planned looks (bounded 1..365, junk falls back to 30) and each look
is judged at the Bonferroni per-look alpha `alpha / max_days`, with
the difference CI at the same corrected level, so peeking cannot
manufacture significance at the nominal alpha. Only the first
`max_days` days are considered; malformed rows are invalid_input.

Zero visitors with zero conversions is a real empty sample and
reports `insufficient_data` (not `invalid_input`) in both
frameworks and the REL-030 suite; conversions without visitors are
invalid.

## Residuals re-probed at the exact old head and fixed

- Zero-visitors contract contradicted its own tests
  (`invalid_input` from a dead insufficient-data branch); evidence
  claimed 8 tests while 13 were present. Both fixed/refreshed.
- `sequential_test` had no alpha-spending/peeking correction and
  accepted unbounded `max_days` (`10**400`); extra row keys were
  ignored and oversized daily lists were walked. Fixed above;
  exact list/dict rows, exact keys, bounded counts.
- Caller-weakened rule within the old clamps (min 30 / alpha 0.1)
  declared a winner in frequentist, Bayesian, stored-rule, and
  experiment paths. Fixed by the floors above.
- Malformed variants raw-crashed: string/non-dict variants
  (`TypeError`), missing allocation/name (`KeyError`), surrogate
  variant name (`UnicodeEncodeError`); junk allocation and
  credential-shaped variant names were accepted and echoed.
  `create_experiment` now validates exact list/dict shape, keys,
  safe bounded names (no surrogate/control/zero-width/
  credential-shaped, never echoed), finite allocation in (0, 1]
  summing to 1, duplicate names on the folded form, bounded
  target sample size — all as typed `ValueError`.
- A tiny 1/1 treatment blocked a separated eligible variant
  (insufficient_data). Only variants meeting the predeclared
  minimum are now eligible to win or block; Bonferroni still
  applies across all non-control comparisons.
- Credential-shaped `method` was echoed verbatim as
  `analysis_method`; non-string methods passed through. Method is
  now an allowlist (`frequentist` / `bayesian`); anything else is
  `invalid_input` with `analysis_method="invalid_method"`, never
  echoed. Bayesian analysis with impossible counts raw-crashed
  (`math domain error`); it is now a typed non-decision, and rates
  are computed from counts, not a stored `conversion_rate`.
- Workflow UTP-062 line is a standalone unfiltered line in the
  test-cortex tier-1 test step on current main (main workflow
  sha256 `df837e54…` verified byte-exact before the +3-line edit,
  YAML validated).

## Proof

- Regression tests `Cortex/tests/unit/test_utp062_ab_uncertainty.py`:
  20 tests (13 carried, 7 regressions), wired unfiltered into
  test-cortex CI. Direct local run 20/20 on the replacement;
  the same suite against the exact old head passes 12/20.
  REL-030 suite direct run 9/9.
- Probe `docs/collaboration/UTP-062-PROBE.py`: 9/9 (close-rate
  reference match, separated winner, insufficient/zero/missing
  non-decisions, experiment close/insufficient/zero/control-wins,
  weakened-rule clamp, sequential Bonferroni + bounded max_days,
  malformed variants typed + tiny-variant + method not echoed).

## Five states

implemented YES / tested PARTIAL (local direct + probe; fresh CI on
the replacement head to confirm) / merged NO / deployed NO /
production-verified NO. No self-merge; paired verification
requested. #4751 is for coordinator superseded-close after
verification. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8091140487): segment/skeleton credential screen both modules, secretary-1 accepted, shadow variant duplicate. Tests 21/21 local stubbed. Replacement for #4966 head a262de949f54d3572c6f0df44f233bd66a9de894, claim hub #4985 8104062493, base main c704d80aea99.

— Muse 11
