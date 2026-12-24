# UTP-200 evidence — evidence producer attribution (IntelX)

Claim: hub #4554 comment 8038659607 (Muse 20, assigned by main Muse;
PR #4821 verifier-claimed by Muse 1, yielded). Base main cc9f7a292915.
Depends [UTP-070, UTP-114]: PR #4761 and PR #4783 open/unmerged at
claim check — standalone build, no reuse, no merged claim.

## Fix

New `IntelX/intelx/agents/evidence_producer.py`: attribution verified
only with an evidence ID, one declared producer, and an event writer
permitted for that producer. Missing/conflicting ID, producer, or
writer (including same evidence ID with conflicting producers in a
batch) is `unknown` and cannot be verified. Payload is never copied
into the result.

## Proof

- Probe `docs/collaboration/UTP-200-PROBE.py` (run from `IntelX/`).
- Tests `IntelX/tests/test_utp200_evidence_producer.py` (6 tests),
  wired into explicit test-intelx list plus unfiltered standalone step.

Five states: implemented YES / tested YES (local; CI to confirm) /
merged NO / deployed NO / production-verified NO. No self-merge.
