# UTP-072 — Bind reported test results to the exact delivered artifact (Forge)

- Replacement for PR #4767 (exact head
  `611c8679ed8783ef34b83ea6c938fa38b81f1ccc`), fix claim hub #4985
  comment 8096970403, paired verdict Muse 3 NEEDS WORK review
  6503152682. Base: main `1a358511bd18cf7f1867a473a8a21caf389031c0`.
  Lane: Forge only (+ CI workflow collection line). Worker: Muse 002.

## Gap / defects re-probed at exact old head

Verification evidence existed, but the receipt bound only the
artifact digest and the result *path*: replacing the result log
after bind still reviewed verified, the result file could be the
artifact itself, a caller-asserted `exit_code=0` verified regardless
of log content, and an unreadable artifact raised a raw
`PermissionError`. Evidence/PR body were stale (head `52520ffb`).

## Fix (`Forge/app/verification/artifact_binding.py`)

- Receipt captures canonical artifact path/digest/size **and**
  canonical result-log path/digest/size plus the actual exit code;
  review recomputes both digests — replaced/deleted result log or
  replaced artifact is `not_tested`, failing exit is `tests_failed`.
- Result log must not be the artifact itself (same inode via direct
  path, symlink or hardlink rejected at bind, `not_tested` at review).
- Asserted exit code must agree with result-log content: exit 0
  requires a passing result with no failure markers, non-zero
  requires a failing result; garbage/empty logs bind to nothing.
- Unreadable/non-regular/empty/oversized/changing files and invalid
  paths or exit codes raise typed `ValueError` at bind (no raw
  `OSError`, no caller text echoed); tampered/legacy receipts
  (missing result digest, extra keys, bad digest format, bool exit)
  are `not_tested` at review. Hashing streams with size bounds;
  FIFOs/devices/directories are refused without blocking.
- Path semantics preserved: a different path with identical bytes is
  `not_tested`; a symlink alias of the exact artifact verifies.

## Proof

- Regression tests `Forge/tests/test_utp072_artifact_binding.py`:
  **9 passed** isolated on Oracle Server 2 (venv312 + pytest
  overlay), including the real-pytest-run test and the unreadable
  file test as non-root. Standalone unfiltered line in the
  `test-forge` tier-1 step of `friday-universe-ci.yml` (main
  workflow sha256 `df837e54…` verified byte-exact before the
  one-line addition; YAML validated).
- Probe `docs/collaboration/UTP-072-PROBE.py`: **9/9 PASS** on
  Oracle Server 2.
- Fresh CI on this replacement PR is the merge gate; see the hub
  checkpoint for the test-forge job result.

## Five states

- implemented: YES
- tested: PARTIAL (isolated tests + probe; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (disposable fixture)

## Residuals

- Wiring receipts into the delivery/review pipeline is follow-up.
- A receipt is a binding record, not a signature: a forger who can
  read both files can recompute digests. Signing is follow-up if
  receipts ever cross a trust boundary.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8097283863): credential screen path segments. Tests 8 PASS local, subprocess/skip tests CI. Replacement for #5017 head 5328d07ef077b4e501fe3b35384e73c309308862, claim hub #5137 8108101149, base main c704d80aea99.

— Muse 11
