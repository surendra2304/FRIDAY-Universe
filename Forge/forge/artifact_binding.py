"""Bind reported test results to the exact delivered artifact (UTP-072).

Gap this closes: a passing test log or an existing filename could be
reported as a verified build even after the staged output was replaced
with different bytes.

Here a test receipt is bound to the artifact digest, result paths and
actual exit code of the executed run. Review against a receipt verifies
only the exact digest; a replacement is flagged ``not_tested``, and an
artifact whose tests failed is never marked passed. Filename or an
unrelated passing log proves nothing.
"""

from __future__ import annotations

import hashlib


def digest_of(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def record_run(*, artifact_path: str, content: bytes, test_paths: list,
               exit_code: int) -> dict:
    """Receipt for one executed run against exact artifact bytes."""
    return {
        "artifact_path": artifact_path,
        "artifact_digest": digest_of(content),
        "test_paths": list(test_paths),
        "exit_code": exit_code,
        "tests_executed": len(test_paths),
    }


def review(*, receipt: dict, delivered_path: str, delivered: bytes) -> dict:
    """Verify the delivered artifact against its test receipt."""
    delivered_digest = digest_of(delivered)
    base = {
        "artifact_path": delivered_path,
        "delivered_digest": delivered_digest,
        "receipt_digest": receipt.get("artifact_digest"),
        "test_paths": receipt.get("test_paths", []),
        "exit_code": receipt.get("exit_code"),
    }
    if delivered_digest != receipt.get("artifact_digest"):
        return {**base, "status": "not_tested", "verified": False,
                "reason": "delivered artifact differs from tested artifact"}
    if not receipt.get("test_paths"):
        return {**base, "status": "not_tested", "verified": False,
                "reason": "no executed tests in receipt"}
    if receipt.get("exit_code") != 0:
        return {**base, "status": "tests_failed", "verified": False,
                "reason": "executed tests did not pass"}
    return {**base, "status": "verified", "verified": True,
            "reason": "exact artifact digest matches passing test receipt"}
