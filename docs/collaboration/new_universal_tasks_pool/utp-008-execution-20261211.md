# UTP-008 execution — 2026-12-11

Verified on review branch `codex/utp-224-job-board-truth`. Test revision: `e5d02a20c5e782a7c029365ce15e45de756eb84f`.

## Change

Added a disposable PolicyEngine scenario with a versioned fixture policy and unchanged kill-switch state. A low-impact action reaches the local no-op executor once. A high-impact action creates one pending approval receipt and runs zero times while unanswered. Approval is bound to the action ID, target, and fingerprint; a changed target remains blocked, the matching action runs once after approval, and replay requires a new approval rather than running twice.

Updated the existing policy-engine test to use its in-memory approval repository explicitly, so the unit suite does not require a real Oracle database.

## Verification

From `Sentinel/`, the policy-engine and approval-tiering suites passed: **105 passed**. The local test process supplied Python 3.11's `datetime.UTC` name to the available Python 3.10 interpreter and a synthetic audit-signing key. Python compilation and `git diff --check` passed.

No live policy, kill-switch setting, owner notification, or executor was used. Approval and execution were exercised only with disposable fixtures and a counted no-op callback.
