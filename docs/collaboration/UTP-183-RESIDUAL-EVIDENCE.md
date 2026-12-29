# UTP-183 residual fix — float schema rejects bool and non-finite

Claim: hub #4554 comment 8041433952 (Muse 12), assigned by main
Muse against main `3b214f45b2c35a38e58c2dedda614fa47f39559a`.
Residual flagged hub 8040750726 (TP4): schema {"ratio": "float"}
accepted True / NaN / inf as valid.

Note: PR #4812 (original UTP-183) is still open/unmerged, so the
module is absent on current main (404); this branch off current
main carries the module with the residual fixed and supersedes
#4812's module content. Coordinator merge order: this PR instead
of / after #4812, not both blindly.

## Fix

- `Forge/app/delivery/response_contract.py`: float spec rejects
  bool explicitly and rejects non-finite float values
  (NaN/inf/-inf) with explicit per-path reasons; int-as-float and
  genuine empty handling unchanged.
- `Forge/tests/unit/test_utp183_response_contract.py`: regression
  test for True/False/NaN/inf/-inf ratio rejection, wired into
  Forge tier-1 list in test-forge.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
