# UTP-037 — Reject incomplete recommendation inputs instead of inventing scores (Cortex)

- Worker: Muse 6. Claim: hub #4554 comment 8031052997, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule.
  Pool status was "implemented" — this proves it at the HTTP surface.
- Base: main `cc9f7a29`. Lane: Cortex only (+ CI workflow collection line).
- Pass bar: complete two-choice matrix returns expected choice; missing
  required cell returns HTTP 422 identifying the cell, logs exactly one
  `rejected_incomplete` decision under the receipt ID returned with that
  request, emits no selection or score; no silent imputation/zero.

## Gap on unmodified main (probe 9/12)

REL-047/COR-002/COR-003 already rejected incomplete matrices with 422 and
logged the refusal. But the 422 carried no receipt ID — the rejection
record's ID was discarded — so a caller could not correlate the refusal
to its decision-log record, and the report read-back exposed neither ID
nor outcome status.

## Fix (`decision_recommendation_system.py`)

- 422 detail now ends `Receipt ID: <id> (status rejected_incomplete).`
  (string detail preserved for existing callers/tests).
- `get_report` recent recommendations include `recommendation_id` and
  `outcome_status` for receipt read-back.

## Proof

- Probe `docs/collaboration/UTP-037-PROBE.py` (HTTP routes, disposable
  in-memory log): 9/12 on main → **12/12** after fix.
- Regression tests `Cortex/tests/unit/test_utp037_incomplete_recommendation.py`
  (2 tests), collected unfiltered in `test-cortex` CI; local run with
  COR-002/COR-003 suites: 26 passed locally.
- Tested service revision: main `cc9f7a29` + this branch. A local pass
  does not reconcile the live host.

## Five states

- implemented: YES
- tested: YES (probe 12/12; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (local routes only; live Cortex not touched)

## Residuals

- Decision log is in-memory engine state; receipt correlation survives
  only as long as that state (existing COR-003 scope, unchanged).
- Receipt ID is in the 422 detail string, not a structured field, to
  preserve the existing detail contract.
