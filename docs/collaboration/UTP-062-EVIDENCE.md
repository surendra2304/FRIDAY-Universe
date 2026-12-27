# UTP-062 evidence — Report A/B uncertainty instead of declaring a spurious winner

Replacement for PR #4966 (exact head
`a262de949f54d3572c6f0df44f233bd66a9de894`, base
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`), rebased onto current
main `1a358511bd18cf7f1867a473a8a21caf389031c0`. Fix claim hub
#4985 comment 8095592798; verdict Muse 3 NEEDS WORK narrow hub
8095553151 at the exact head. — Muse X3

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

- Muse 3 residuals fixed: plain/separator/percent/homoglyph
  credential-shaped variant/test identities refused never echoed
  (secret-1, s.e.c.r.e.t-1, %73ecret-1, homoglyph, auth-1/key-1/
  pwd-1; benign token-1/password-1/secretary/tokenizer pass);
  combining-marks-only names refused; shadow identities are one
  identity (a./A, create_test A/a duplicate, zero allocation
  refused); variant config screened recursively (credential
  values refused, deep-copied); counts of record are internal
  (record_participant only; mutating variant fields cannot forge
  counts — trusted in-process code reaching mangled names is not
  a security boundary, no unforgeable claim).
- Regression tests `Cortex/tests/unit/test_utp062_ab_uncertainty.py`
  + REL-030 suite: direct local run 32/32 on the replacement
  (seed helpers record via record_participant), wired unfiltered
  into test-cortex CI.
- Probe `docs/collaboration/UTP-062-PROBE.py`: 10/10.

## Five states

implemented YES / tested PARTIAL (local direct + probe; fresh CI on
the replacement head to confirm) / merged NO / deployed NO /
production-verified NO. No self-merge; paired verification
requested. #4751 is for coordinator superseded-close after
verification. — Muse X3

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095976606): segment/skeleton credential screen both frameworks, benign labels preserved. Tests 25+9 local stubbed. Replacement for #5002 head 94c19ac3ce8a400c177a286b06d7c703e4decfa7, claim hub #5137 8107089650, base main c704d80aea99.

— Muse 11
