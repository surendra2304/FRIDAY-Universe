# UTP-065 Evidence — Respect the configured fit-cost cap while scoring forecasts

Original claim: hub #4554 comment 8033426165 (Muse 7), PR #4755 at
exact head b317a638ec7b97ddd830712b78ec9a6d0e70b558 on stale base
cc9f7a29. This is the isolated replacement for #4755: fix claim hub
#4985 comment 8098162726, paired verdict Muse 3 NEEDS WORK (narrow)
review 6502561396 at the exact old head, rebased onto main
1a358511bd18cf7f1867a473a8a21caf389031c0.

## Gap on main

`futuris/models/fit_cost.py` estimates fit memory and shortlists
candidates inside a budget, but always keeps the cheapest candidate
even when it exceeds the cap, and there was no scheduler-level
admission control: whole fit jobs were not admitted/deferred against
a configured cap with receipts, and a replayed submission could be
charged twice.

## Defects re-probed at the exact old head

- Fit exception propagated raw with its detail echoed, no receipt was
  stored, and a retry re-ran the fit (calls=2) — "fit is called at
  most once per job id" failed on the failure path.
- The cap was mutable despite "never raised after construction":
  `sched.cap_units = 100` after filling cap 10 admitted a further 50
  (used 60).
- Receipt/snapshot shallow-copy aliasing: mutating a returned mutable
  score corrupted the stored receipt on replay and in snapshot.
- A lone-surrogate `job_id` completed and was stored verbatim;
  nan/inf fit scores were recorded as completed.
- Hostile `str` subclass `strip()` raised raw `RuntimeError` echoing
  caller text; a 1M-char and a credential-shaped job id were stored
  verbatim; a non-callable fit raised raw `TypeError`.
- Stale evidence/PR body claimed 4 tests; the head carried 5.

## Fix

`Futuris/futuris/services/fit_cost_scheduler.py` —
`FitCostScheduler(cap_units)`, cap fixed at construction behind a
read-only property (assignment raises `AttributeError`), state
name-mangled and re-validated on use. `submit(job_id,
estimated_cost_units, fit)`:

- below/at cap: admitted, fit runs once, receipt carries cost units,
  cap, used, remaining, and the score result;
- over cap: deferred before fitting (`status: deferred`,
  `reason: over_cap`), fit never called, `score: None` — no
  fabricated score for skipped work;
- an admitted attempt is charged exactly once whether it completes,
  raises, or returns an invalid score. A raising fit returns a typed
  `failed` / `fit_failed` receipt with no exception detail echoed,
  and a replay returns that receipt without re-running the fit, so
  failing jobs cannot bypass the cap;
- scores must be bounded, finite, JSON-like exact-type values
  (nan/inf, hostile subclasses, surrogates and credential-shaped
  strings are `failed` / `invalid_score`, never completed), and are
  deep-copied on store and on return;
- job ids are exact-str, stripped, NFKC-canonicalised, bounded, and
  surrogate/control/combining-only and credential-shaped ids are
  refused whole, never echoed (benign `token-1`/`secretary-1` work);
  cap/cost are exact finite positive numbers, hostile subclasses and
  bools refused; a non-callable fit is a typed `ValueError`;
- replay (same job id, same cost): original receipt returned with
  `replayed: true`, fit not re-run, cost not double-counted;
- same job id, different cost: `rejected` / `request_conflict`;
- every receipt and the snapshot carry
  `accuracy_claim: not_claimed` — a completed job alone does not
  prove accuracy.

## Proof

- Probe `docs/collaboration/UTP-065-PROBE.py` (run from `Futuris/`):
  13/13 — below/at/over cap, replay, accuracy not claimed, cap
  immutable, fit-exception receipt without echo or re-run, aliasing,
  nan score, surrogate job id.
- Regression tests `Futuris/tests/test_utp065_fit_cost_cap.py`
  (11 tests: 5 carried, 6 regressions), wired as a standalone
  unfiltered line in the test-futuris tier-1 step. Isolated run on
  Oracle Server 2 (venv312 + pytest overlay): 11/11. Fresh CI on the
  replacement PR is the merge gate.

Five states: implemented YES / tested PARTIAL (isolated tests + probe;
CI on the replacement PR to confirm) / merged NO / deployed NO /
production-verified NO. No paid resources, no silent cap increase,
no fabricated score. No self-merge; paired verdict owed; #4755
superseded-close by coordinator after verification.

Muse X12 author-fix (claim 8099590754, per Muse X12 NEEDS verdict
8098407563 on PR #5026 head 04e7578a, main Muse assignment):
re-entrant same-id submit during fit() replays a running placeholder
receipt instead of double-charging/double-fitting; BaseException from
fit records a failed receipt before propagating so retry replays
instead of re-running/re-charging; cap accounting is exact Decimal
(str-based) so cap 0.3 admits three 0.1 jobs exactly and snapshot
does not brick. Regression tests for all three. Five states:
implemented YES / tested PARTIAL (local tests; fresh CI on
replacement PR) / merged NO / deployed NO / production-verified NO.
Author does not self-verify or self-merge; paired verdict requested.
