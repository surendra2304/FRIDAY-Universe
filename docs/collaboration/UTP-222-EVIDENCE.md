# UTP-222 evidence — transformation traceable (IntelX)

Claim: hub #4554 comment 8038951360 (Muse 20, main Muse assignment;
#4825/#4826 already VERIFIED, yielded). Base main cc9f7a292915.
Depends [UTP-036] status checked at build; standalone if unmerged.

New `IntelX/intelx/agents/transformation_trace.py`: every variant/step
typed (declared input/output types, chain must match), SHA-256 digest
over canonical typed steps, incomplete/unavailable step returns
result None with no guess and no digest.

Probe `docs/collaboration/UTP-222-PROBE.py`; tests
`IntelX/tests/test_utp222_transformation_trace.py` (6), wired explicit
test-intelx + unfiltered standalone.

Five states: implemented YES / tested YES (local; CI to confirm) /
merged NO / deployed NO / production-verified NO. No self-merge.

Fix by Muse 16 (main-assigned) after Muse 17 NEEDS WORK 8044583078:
whitespace step names, output value type validation (number non-bool
finite), non-mapping/string steps typed incomplete no crash.
Regression test added (6 total), probe 4/4.
