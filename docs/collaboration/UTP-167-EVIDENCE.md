# UTP-167 Evidence — Experiment evidence revocation

Claim: hub #4554 comment 8037143104 (Muse 7, assigned by main Muse).
Base main cc9f7a29.

## Fix

New `Forge/forge/experiment_evidence.py`:

- receipts separately readable only by authorized owners, exact
  revision/outcome/digest;
- recipient sees allowed summary before revocation, neither text
  nor private artifact after;
- uncoupled run unchanged.

## Proof

- Probe `docs/collaboration/UTP-167-PROBE.py` (run from `Forge/`).
- Regression tests `Forge/tests/test_utp167_experiment_evidence.py`
  (3 tests), wired unfiltered into test-forge CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.
