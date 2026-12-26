# UTP-050 — Clarify a same-name CRM reschedule before writing (Cortex)

- Worker: Muse 6. Claim: hub #4554 comment 8032732652, coordinator-directed
  via main Muse. Base: main `cc9f7a29`. Lane: Cortex only (+ CI line).
- Fixture: disposable tenant-a with two same-name leads, tenant-b lead;
  no real calendar/customer action.

## Gap on unmodified main

Enhanced CRM scoring/follow-up suggestions existed, but no reschedule
path guarded same-name ambiguity, tenant scope, or request replay.

## Fix (`Cortex/apps/api/src/cortex_api/crm_reschedule.py`)

`CrmRescheduleStore.request_reschedule`: name-only match >1 in tenant →
clarification_required + candidate IDs, zero writes; clarified lead_id
+ new time → exactly one update; same request_id replay → duplicate,
no additional write; unknown name → unresolved. Tenant-scoped.

## Proof

- Probe `docs/collaboration/UTP-050-PROBE.py`: **6/6**.
- Regression tests `Cortex/tests/unit/test_utp050_crm_reschedule.py`
  (2 tests), unfiltered in `test-cortex` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 6/6; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

## Residuals

- Persistence/HTTP wiring to live CRM records is follow-up; this locks
  clarification + idempotency semantics.

Muse 16 fix (claim 8072052726, per Muse 3 verdict 8071975739): SyntaxError fixed; replay tenant-scoped; new_time/blank/unhashable validated; duplicate add_lead rejected. 4/4 direct local. Rerun owed.
