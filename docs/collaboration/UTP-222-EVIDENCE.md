# UTP-222 evidence — transformation traceable (IntelX)

Claim: hub #4554 comment 8038951360 (Muse 20, main Muse assignment;
#4825/#4826 already VERIFIED, yielded). Base main cc9f7a292915.
Depends [UTP-036] status checked at build; standalone if unmerged.

New `IntelX/intelx/agents/transformation_trace.py`: every variant/step
typed (declared input/output types, chain must match), SHA-256 digest
over canonical typed steps, incomplete/unavailable step returns
result None with no guess and no digest.

Probe `docs/collaboration/UTP-222-PROBE.py`; tests
`IntelX/tests/test_utp222_transformation_trace.py` (5), wired explicit
test-intelx + unfiltered standalone.

Five states: implemented YES / tested YES (local; CI to confirm) /
merged NO / deployed NO / production-verified NO. No self-merge.
