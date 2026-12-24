# UTP-272 Evidence — deterministic specificity check

Claim: hub #4554 comment 8040073575 (Muse 11). Base main cc9f7a292915.
Pool: Inference, proposed, depends_on [UTP-090, UTP-214] — standalone
benign fixture phrases, tool invocation disabled.

## Fix

New `Inference/app/providers/specificity_check.py` — specific
multi-word signals outweigh incidental shared words; tie/no signal
returns typed clarification instead of misrouting; repeatable output;
nothing dispatched.

## Proof

- Probe `docs/collaboration/UTP-272-PROBE.py` (run from `Inference/`).
- Regression tests `Inference/tests/test_utp272_specificity_check.py`
  (4 tests), wired into the explicit test-inference CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
