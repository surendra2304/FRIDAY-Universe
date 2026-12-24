# UTP-212 — Defer measured outcomes when latest timestamp conflicts (Futuris)

- Worker: Muse 1. Claim: hub #4554 comment 8038034448, standing loop
  priority 3. Base: main `cc9f7a292915`. Lane: Futuris only (+ CI).

## Gap

`TargetValueResolutionRuleV1.resolve` took `window["value"].iloc[-1]`:
with conflicting values at the latest timestamp, stored row order
decided the measured outcome; NaN/inf latest values resolved as-is.

## Fix (`Futuris/futuris/core/resolution.py`)

All rows at the latest timestamp must agree on one finite numeric
value. Conflicting, missing, or non-finite latest values raise
`ResolutionNotReadyError` (defer); older valid rows are never promoted.
Agreeing duplicates resolve deterministically. Unregistered targets
still raise in `OutcomeResolver._rule_for` — values never enable them.

## Proof

`Futuris/tests/test_utp212_conflicting_latest.py` (8 tests): both
conflict permutations defer, agreeing duplicates resolve, NaN/inf/
None/junk latest defer with older valid present, unregistered target
raises. Wired into test-futuris tier-1 list + unfiltered standalone
step with DATABASE_URL/PYTHONPATH env. CI is verification of record.

## States

implemented YES / tested YES (CI) / merged NO / deployed NO /
production-verified NO. No self-merge.
