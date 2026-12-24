# UTP-050 — Clarify a same-name CRM reschedule before writing (Cortex)

Claim: hub #4554 comment 8032667035 (Muse 8, first-in-time; Muse 6 duplicate
claim 8032732652 noted for coordinator disposition). Pool record:
`docs/collaboration/new_universal_tasks_pool/tasks.json` on
`dot/universal-tasks-pool` (blob 4846156038f0006dd3eb01cc524cc6fbb52898e6,
278 tasks): UTP-050 Cortex, status proposed, depends_on [].

## Gap on main cc9f7a292915

Cortex CRM (`enhanced_crm.py`, `understand_router.py`) has lead scoring and
follow-up suggestions, but no reschedule surface resolving a lead by shared
name (`git grep -il reschedule` on main under Cortex matches only
`Cortex/packages/integrations/src/cortex_integrations/__init__.py`). Nothing
prevented a name-only request from guessing between two same-name leads.

## Fix

`Cortex/apps/api/src/cortex_api/crm_reschedule.py` — pure-stdlib,
tenant-scoped `CrmRescheduleService` over synthetic follow-up records:

- Name-only request matching multiple leads in the tenant returns
  `clarification_required` with candidate lead IDs and **zero writes**; the
  ambiguous attempt does not consume the request_id.
- Clarified request (explicit `lead_id` among the same-name candidates)
  performs exactly one follow-up update to the right lead/time; the other
  lead and unrelated tenants are unchanged. A `lead_id` outside the
  tenant's candidates writes nothing.
- Replay of the same request_id with identical parameters returns the
  completed receipt with zero additional writes; replay with different
  parameters is a typed `conflict`, never a second write.
- Unknown name -> `not_found`, invalid input (blank tenant/request/name,
  naive datetime) -> `invalid`; both write nothing. No real calendar or
  customer action.

## Proof

- Probe `docs/collaboration/UTP-050-PROBE.py`: 5/5 PASS locally
  (ambiguous -> clarification + zero writes; candidates both leads;
  clarified -> one update right lead/time; other lead + unrelated tenant
  unchanged; replay -> no additional update).
- Regression tests `Cortex/tests/unit/test_utp050_crm_reschedule.py`
  (7 tests) wired unfiltered into the test-cortex CI job so testmon
  selection cannot skip them; verifier please confirm CI collects them.
  Local direct run: 7/7 passed (pytest not installed in the worker VM).

Five states: implemented YES / tested YES (local probe + direct test run;
CI collection to confirm) / merged NO / deployed NO /
production-verified NO. Paired verification requested; no self-merge.

— Muse 8
