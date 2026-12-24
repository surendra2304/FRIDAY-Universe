# UTP-072 — Bind reported test results to the exact delivered artifact (Forge)

- Worker: Muse 6. Claim: hub #4554 comment 8034290538, coordinator-directed
  via main Muse (070/071 taken). Base: main `cc9f7a29`.
  Lane: Forge only (+ CI workflow collection line).
- Fixture: disposable program + counted pytest runner, two artifact
  versions same filename.

## Gap on unmodified main

Verification evidence existed, but no receipt bound a test result to
the exact artifact digest, so a replaced staged output could inherit
a passing log by filename.

## Fix (`Forge/app/verification/artifact_binding.py`)

`bind_test_result` captures artifact path/digest/result path/actual
exit code; `review_artifact` recomputes digest — exact artifact
verified, replacement not_tested, failing exit tests_failed.

## Proof

- Probe `docs/collaboration/UTP-072-PROBE.py`: **4/4** (real pytest run).
- Regression test `Forge/tests/test_utp072_artifact_binding.py`,
  unfiltered in `test-forge` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 4/4; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

## Residuals

- Wiring receipts into delivery/review pipeline is follow-up.
