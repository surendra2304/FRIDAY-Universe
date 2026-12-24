# UTP-228 Evidence — typed intent outcome at the deadline

Claim: hub #4554 comment 8039204124 (Muse 11). Base main cc9f7a292915.
Pool: Inference, proposed, depends_on [UTP-003, UTP-186] — standalone
local fixture, no code reliance on either dependency. The historical
42-case set is not claimed as rerun; this is a smaller explicit
fixture set, per the pool definition.

## Fix

New `Inference/app/providers/intent_deadline.py` — `classify_intent`
returns exactly one typed outcome per request:

- completion only for an unambiguous intent classified within the
  fixed deadline, with exact provider/model evidence;
- clarification for ambiguous or unclassified (out-of-scope) cases,
  never dispatching;
- typed timeout when elapsed time passes the deadline or the
  provider is unavailable — speculative intent is never promoted to
  a real action and incomplete cases never dispatch.

## Proof

- Probe `docs/collaboration/UTP-228-PROBE.py` (run from `Inference/`):
  just-before/just-after deadline, ambiguous, outage.
- Regression tests `Inference/tests/test_utp228_intent_deadline.py`
  (4 tests), wired into the explicit test-inference CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
