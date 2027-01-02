# UTP-065 Evidence — Respect the configured fit-cost cap while scoring forecasts

Claim: hub #4554 comment 8033426165 (Muse 7). Base main cc9f7a29.

## Gap on main

`futuris/models/fit_cost.py` estimates fit memory and shortlists
candidates inside a budget, but always keeps the cheapest candidate
even when it exceeds the cap, and there was no scheduler-level
admission control: whole fit jobs were not admitted/deferred against
a configured cap with receipts, and a replayed submission could be
charged twice.

## Fix

New `Futuris/futuris/services/fit_cost_scheduler.py` —
`FitCostScheduler(cap_units)` with no API to raise the cap after
construction. `submit(job_id, estimated_cost_units, fit)`:

- below/at cap: admitted, fit runs once, receipt carries cost units,
  cap, used, remaining, and the score result;
- over cap: deferred before fitting (`status: deferred`,
  `reason: over_cap`), fit never called, `score: None` — no
  fabricated score for skipped work;
- replay (same job id, same cost): original receipt returned with
  `replayed: true`, fit not re-run, cost not double-counted;
- same job id, different cost: `rejected` / `request_conflict`;
- every receipt and the snapshot carry
  `accuracy_claim: not_claimed` — a completed job alone does not
  prove accuracy.

## Proof

- Probe `docs/collaboration/UTP-065-PROBE.py` (run from `Futuris/`):
  below-cap admitted, at-cap admitted with cap exactly reached,
  over-cap deferred before fitting with no fabricated score, replay
  does not double-count, accuracy not claimed, cap unchanged.
- Regression tests `Futuris/tests/test_utp065_fit_cost_cap.py`
  (9 tests), wired unfiltered into test-futuris CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No paid resources, no silent cap increase, no fabricated score.

## TP7 fix 2027-01-02 (Muse TP1 NEEDS WORK 8299069386)

Reservation is charged before `fit()` runs with a pending receipt, so
a reentrant submit cannot overrun the cap or replay the in-flight id.
`cap_units` is frozen after construction. `job_id` is NFKC-normalized,
length/control bounded, and credential/userinfo/colon identities are
rejected without echo (benign secretary-1/task-1 kept). A `fit()`
exception returns a typed `failed`/`fit_failed` receipt (error type
only, no message echo) with the reservation kept. Duplicate #4754
keeper ruling remains coordinator-owed; TP7 does not decide it.
