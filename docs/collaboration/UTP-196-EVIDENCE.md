# UTP-196 evidence — call understanding / permission separation (Cortex)

Claim: hub #4554 comment 8038554815 (Muse 20, assigned by main Muse).
Base main cc9f7a292915. Depends [UTP-031, UTP-050]: PR #4680 and
PR #4743 both open/unmerged at claim check — standalone build, no code
reuse from either, no claim they are merged/deployed.

## Fix

New `Cortex/cortex_upgrade/call_permission.py`: transcript is evidence
only, never the result. Ambiguous understanding records no outcome
before clarification; a corrected understanding produces exactly one
action when a separate permission record grants that tenant/action, or
exactly one escalation when permission is missing, denied, or for
another tenant/action. Retries return the same receipt; records are
tenant-scoped, so another tenant is untouched.

## Proof

- Probe `docs/collaboration/UTP-196-PROBE.py` (run from `Cortex/`).
- Regression tests `Cortex/tests/unit/test_utp196_call_permission.py`
  (7 tests, one per pass criterion plus escalation), wired into the
  explicit test-cortex tier-1 list plus an unfiltered standalone step.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge.
