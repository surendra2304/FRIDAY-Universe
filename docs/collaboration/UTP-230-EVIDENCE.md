# UTP-230 Evidence — partial-evidence self-improvement report

Claim: hub #4554 comment 8039268452 (Muse 11). Base main cc9f7a292915.
Pool: Forge, proposed, depends_on [UTP-041, UTP-072, UTP-175] —
standalone local fixture, no code reliance on dependencies.

## Fix

New `Forge/app/selfrepair/partial_evidence_report.py` — read-only
aggregator over baseline / test-only / measured-change fixture
entries. Baseline and test-only work are labelled and never counted
as deployed progress; a complete before-and-after behavior change
links exact revisions, input and observed outputs; incomplete
baseline evidence and an unavailable contributor remain `unknown`,
never filled in as success. No credentials or real operator account.

## Proof

- Probe `docs/collaboration/UTP-230-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp230_partial_evidence.py`
  (4 tests), wired into the explicit test-forge CI list.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
