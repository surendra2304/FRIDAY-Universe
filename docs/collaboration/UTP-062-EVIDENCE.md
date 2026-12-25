# UTP-062 evidence — Report A/B uncertainty instead of declaring a spurious winner

Claim: hub #4554 comment 8033261583 (2026-12-24T12:42:25Z), per main
Muse direction while UTP-061 PR #4748 CI settles. Pool record:
UTP-062, Cortex, proposed, depends_on [], source FU-0104; FU-0618.

## Gap on main cc9f7a292915

TASK-REL-030 had already made the p-values real in both mounted
frameworks. What remained spurious:

- `ab_experiment_framework.analyze_experiment` always set
  `winning_variant` to the highest observed rate — including close
  rates, tiny samples, and zero participants — and
  `complete_experiment` returned it as the winner. It also compared
  control against itself when control had the highest rate, so a
  separated control-better result could never be significant.
- `ab_test_framework.calculate_significance` had no minimum-sample
  gate (0/5 vs 5/5 declared a significant winner), defaulted missing
  `visitors` to 1000 (invented input), and recorded no counts,
  method, or difference CI — only a score.
- Bayesian branches recommended "choose variant" above 0.90
  posterior (ab_test) / labelled a MAP winner above 0.5
  (ab_experiment) with no minimum sample.

## Fix (predeclared rule)

A winner requires all of: >=100 visitors/samples per variant,
pooled two-proportion p < alpha, and the Wald difference CI
excluding zero. Results record decision
(winner / no_winner / insufficient_data / invalid_input), counts,
method, difference and difference_ci. Insufficient or invalid input
is an explicit non-decision (status inconclusive in ab_test;
winning_variant "" in ab_experiment); missing counts are invalid,
never defaulted. Bayesian choose/MAP labels require the same
minimum and posterior beyond 0.95/0.05. `auto_run_test` now passes
the test's predeclared min_sample_size/significance_threshold.
REL-030 zero-visitors expectation updated to the explicit
non-decision.

## Proof

- Probe `docs/collaboration/UTP-062-PROBE.py`: 6/6. Close-rate
  cohort (500/1000 vs 520/1000) no winner with p/CI matching an
  independently computed reference; separated fixture
  (100/1000 vs 200/1000) winner B, CI excludes zero; 5/variant,
  zero-size and missing-count cases are non-decisions; experiment
  framework close/insufficient/zero name no winning variant and a
  separated control-better fixture wins as control.
- Regression tests `Cortex/tests/unit/test_utp062_ab_uncertainty.py`:
  8 tests, wired unfiltered into test-cortex CI. Local direct run
  8/8 (pytest not installed in worker VM; web/auth deps stubbed —
  statistics do not use them). REL-030 suite direct run 9/9.
  Verifier please confirm CI collects and passes them.

## Five states

implemented YES / tested YES (local probe + direct run; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 8

Muse 16 fix (claim 8071476823, per Muse 3 verdict 8071421707): alpha/min_sample junk clamped; sequential alpha honored, empty/malformed typed; experiment Bonferroni, count-rate winner, duplicate control invalid, converted strict bool, counts bounded. 9/9 direct local. Rerun owed.

Muse 16 fix (claim 8071823276, per Muse 1 verdict 8071663303): hostile dict/int exact-type; sequential max_days typed; duplicate variants rejected; surrogate name rejected. 10/10 direct local. Rerun owed.
