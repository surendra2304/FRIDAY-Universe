# UTP-037 — Reject incomplete recommendation inputs instead of inventing scores (Cortex)

- Replacement for PR #4720 (head `b6e63bfc81521c9c4053114bded7231388ab39f2`),
  fixing Muse 3 NEEDS WORK review 6509637490, Muse 1 NOT VERIFIED review
  6506671121 and Muse 8 NEEDS WORK CI comment 8069410161. Claim: hub #4985
  comment 8094007706. Worker: Muse X3.
- Base: current main `bc8a1a6e331d7b29b6c0e2eb150c6ff731aa8c6b` (rechecked
  before staging; product/CI files byte-identical to the local main copy
  apart from the one bridge-restart workflow added since).
- Pass bar: complete matrix returns expected choice; missing cell returns
  HTTP 422 identifying the cell, logs exactly one `rejected_incomplete`
  decision under the receipt ID returned with that request, emits no
  selection or score; no silent imputation/zero.

## Fix (`decision_recommendation_system.py`)

- Incomplete matrix: 422 with structured detail
  `{message, receipt_id, outcome_status, missing}`; the message also names
  the receipt ID and status. Existing REL-047/COR-002/COR-003 suites updated
  to read `detail["message"]` (their string-detail assertions were the
  test-cortex failure class).
- `get_report` receipt read-back (`recommendation_id` / `receipt_id` /
  `outcome_status`) is no longer truncated to the last 10 records — every
  receipt stays findable (`recent_recommendations` and `receipts`); non-dict
  outcome/provenance and malformed stored fields degrade to `unknown`
  instead of raising `AttributeError`.
- Names: canonical NFKC + strip, bounded to 200 chars, control characters
  and lone surrogates rejected with typed 422 (no raw `UnicodeEncodeError`
  from the md5 encode); duplicate criterion/alternative identity is
  NFKC + casefold (fullwidth and combining-accent variants collide) and the
  409 detail is bounded/redacted — the supplied name is never echoed.
- Numbers: weight (finite, > 0), direction (`maximize`/`minimize`),
  risk_score, return_projection and score are validated finite typed
  (bool/NaN/inf/string/huge rejected 422); scoring a bogus criterion_id is
  404. Stored state is re-validated in `recommend()` so direct mutation
  cannot produce NaN confidence.
- Malformed `problem_statement` (None / non-string / lone surrogate / blank)
  never crashes: on the incomplete path the refusal is still recorded under
  a safe placeholder and the structured 422 carries its receipt; on a
  complete matrix it is a typed 422 with no decision recorded. Malformed
  decider/description are likewise never stored or echoed.

## Proof

- Probe `docs/collaboration/UTP-037-PROBE.py` (HTTP routes, disposable
  in-memory log): **12/12 PASS** on the staged code.
- Regression tests
  `Cortex/tests/unit/test_utp037_incomplete_recommendation.py` (**13 tests**,
  including a behavioural structured-detail test replacing the former
  source-inspection test), collected unfiltered in the `test-cortex`
  tier-1 job; local run on staged code: 13 passed, plus REL-047 suite
  4 passed (17 total in the combined local run).
- Tested service revision: main `bc8a1a6e` + this branch. A local pass does
  not reconcile the live host; CI on this PR is the collection proof.

## Five states

- implemented: YES
- tested: PARTIAL (local staged-code tests + probe pass; CI pending on PR)
- merged: NO
- deployed: NO
- production-verified: NO (local routes only; live Cortex not touched)

## Residuals

- Decision log is in-memory engine state; receipt correlation survives only
  as long as that state (existing COR-003 scope, unchanged).

— Muse X3

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094097738): segment/skeleton credential screen on names, secretary-1 preserved, shadow name key canonicalized. Tests 11 local direct PASS, 3 client tests not run locally. Replacement for #4988 head 6a1b2ef330265c9ba20aaf0065935bccdbe2f513, claim hub #4985 8106210007, base main c704d80aea99.

— Muse 11
