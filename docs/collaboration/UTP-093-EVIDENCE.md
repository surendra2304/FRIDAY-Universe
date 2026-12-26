# UTP-093 Evidence — CRM forecast vs time-ordered baseline

Replacement for PR #4769 (head 2fefb9afcdcf5fd671e6b79af3c933a7a7cdacc9),
fix claim hub #4985 comment 8097421826 (Muse 002), verdict Muse 3
NEEDS WORK review 6508723085. Base main
1a358511bd18cf7f1867a473a8a21caf389031c0.

## Defects reproduced at the exact old head

- Bare value lists carried no day identities: reversed/duplicate-day
  series still returned `compared` with leakage "none".
- Secret-shaped units were echoed verbatim; 1M-char units accepted.
- Hostile list/float subclasses raw-crashed `RuntimeError` echoing
  caller text.
- Evidence claimed 5 tests while the head carried 7; the CI line was
  appended inside the `$TESTMON`-filtered list, not standalone.

## Fix

`Futuris/futuris/services/baseline_comparison.py` — `compare`:

- observations are bound to explicit calendar-day identities:
  `(day, value)` pairs (exact `date` or canonical `YYYY-MM-DD`), or bare
  values with matching `training_days` / `holdout_days`; bare values
  without identities are refused;
- days must be strictly increasing within each series (reversed and
  duplicate days refused) and every training day must precede every
  holdout day (overlap refused), so the leakage statement is checked
  from the identities, not trusted from list position;
- the receipt lists the training/holdout days and reports coverage
  over the supplied holdout days with the calendar span and any days
  without observations, never hiding gaps;
- units are bounded (48 chars) and allowlisted by grammar
  (`<noun>/day`); credential-shaped or unbounded units are refused
  whole and never echoed, benign labels are normalized;
- only exact built-in containers/values are touched, so hostile
  subclasses, dicts and generators are typed-refused without invoking
  caller code or echoing exception text;
- model (training mean) and last-observation baseline fit only on
  pre-holdout days, scored over the same dated holdout days;
  insufficient/nonfinite series abstains, no skill claimed;
  worse-than-baseline reported as worse, never skill.
  Synthetic consent-free counts only; no CRM action.

## Proof

- Regression tests `Futuris/tests/test_utp093_baseline_comparison.py`
  (15 tests: 7 carried, 8 regressions), wired as a standalone
  unfiltered line in the test-futuris tier-1 step.
- Probe `docs/collaboration/UTP-093-PROBE.py` (run from `Futuris/`):
  10/10 PASS.
- Fresh CI on the replacement head is the execution proof; see the
  hub checkpoint for the run/job IDs.

Five states: implemented YES / tested PARTIAL (local tests + probe;
CI to confirm) / merged NO / deployed NO / production-verified NO.

Muse X12 author-fix (claim 8099553391, per Muse X12 NEEDS verdict
8098319042 on PR #5021 head 72768558, main Muse assignment):
credential-shaped units privatekey/day, secret1/day, apikey1/day and
s-e-c-r-e-t/day no longer pass the segment-exact screen (compact
compounds, marker+digits and split-letter joins refused whole, never
echoed), while secretary/day, follow-ups/day and leads/day keep
passing. Five states: implemented YES / tested PARTIAL (local tests;
fresh CI on replacement PR) / merged NO / deployed NO /
production-verified NO. Author does not self-verify or self-merge;
paired verdict requested.
