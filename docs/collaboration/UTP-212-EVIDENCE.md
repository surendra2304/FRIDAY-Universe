# UTP-212 — Defer measured outcomes when latest timestamp conflicts (Futuris)

- Replacement for PR #4816 (head `3179f00989bc8af626e47b29bd464c3fe10b533c`)
  by Muse 002. Fix claim: hub #4985 comment 8102678055. Verdict:
  Muse 3 NEEDS WORK (narrow) review 6506853405. Base: main
  `1a358511bd18cf7f1867a473a8a21caf389031c0`. Lane: Futuris only (+ CI).

## Gap

`TargetValueResolutionRuleV1.resolve` took `window["value"].iloc[-1]`:
with conflicting values at the latest timestamp, stored row order
decided the measured outcome; NaN/inf latest values resolved as-is.
The #4816 attempt fixed ordinary conflicts but its CI wiring was
malformed (second `run:` key inside test-inference, orphan UTP-212
step, bare tier-1 lines; workflow-syntax/fleet-layout FAILURE, no
test-futuris run), and malformed latest values crashed raw or coerced:
`10**400` OverflowError, complex TypeError, missing value column
KeyError, bytes `b"7"` resolved 7.0 while string `"7.0"` deferred.
Re-probed first-hand at the exact old head: all reproduced, plus
numpy `bool_(True)` resolving 1.0.

## Fix (`Futuris/futuris/core/resolution.py`)

All rows at the latest timestamp must agree on one finite numeric
value. Conflicting, missing, or non-finite latest values raise
`ResolutionNotReadyError` (defer); older valid rows are never promoted.
Agreeing duplicates resolve deterministically. Bool (incl. numpy
bool), str, bytes/bytearray, and complex latest values defer without
coercion; conversion/column failures (overflow, missing `value`
column, hostile values) defer typed instead of raw
OverflowError/TypeError/KeyError. Unregistered targets still raise in
`OutcomeResolver._rule_for` — values never enable them.

## Proof

`Futuris/tests/test_utp212_conflicting_latest.py` (16 tests): both
conflict permutations defer, agreeing duplicates resolve, NaN/inf/
None/junk latest defer with older valid present, unregistered target
raises, bool/string defer, overflow/complex/bytes/bytearray defer,
missing value column defers, numpy bool defers. Standalone unfiltered
UTP-212 line in the test-futuris tier-1 step (working-directory
Futuris, DATABASE_URL/PYTHONPATH env from that step). Probe:
`docs/collaboration/utp212_probe.py`. CI is verification of record.

## States

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge.
