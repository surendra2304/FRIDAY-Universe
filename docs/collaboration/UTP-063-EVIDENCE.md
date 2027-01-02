# UTP-063 — Return a truthful risk report on a fresh service (Cortex)

- Worker: Muse 6. Claim: hub #4554 comment 8033247464, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Cortex only (+ CI line).
- Fixture: disposable framework, empty store then one seeded risk;
  store-unavailable control. No deployment, no real CRM data.

## Gap on unmodified main

Fresh report had no data_status, claimed trend "declining" on an empty
store, reused a stale generated report after seeding (totals lagged),
and store failure had no typed degraded result.

## Fix (`risk_assessment_framework.py`)

- `get_report` computes from current contents; `data_status`
  no_data/ok, `complete`, trend `no_data` when empty.
- `truthful_risk_report(loader)`: store failure → data_status degraded,
  complete False, total_risks None (unknown, not zero), no invented
  items, typed error.

## Proof

- Probe `docs/collaboration/UTP-063-PROBE.py`: **5/5**.
- Regression tests `Cortex/tests/unit/test_utp063_risk_report.py`
  (2 tests), unfiltered in `test-cortex` CI; local run with P11-14
  suite in PR.

## Five states

- implemented: YES
- tested: YES (probe 5/5; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

## Residuals

- HTTP route still calls get_report directly; wiring truthful wrapper
  into route error handling is follow-up.

Muse 16 fix (claim 8071625007, per Muse 3 verdict 8071559729): get_report no regenerate; surrogate/bounded text; treatment risk_id/deadline validated; truthful wrapper forged payload degraded. 4/4 direct local. Rerun owed.
