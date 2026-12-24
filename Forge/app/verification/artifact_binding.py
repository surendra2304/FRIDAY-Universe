"""UTP-072: bind reported test results to the exact delivered artifact.

A receipt captures the artifact path, its SHA-256 digest at test time,
the result path and the actual exit code. Review recomputes the
digest: only the exact tested artifact can be verified; a replacement
(same filename, different bytes) is flagged not_tested, and a receipt
with a failing exit code is never marked passed. Filename existence
or an unrelated passing log proves nothing.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def _digest(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bind_test_result(*, artifact: Path, result_path: str,
                     exit_code: int) -> dict[str, Any]:
    artifact = Path(artifact)
    return {"artifact_path": str(artifact), "artifact_digest": _digest(artifact),
            "result_path": result_path, "exit_code": int(exit_code)}


def review_artifact(*, artifact: Path,
                    receipt: dict[str, Any]) -> dict[str, Any]:
    artifact = Path(artifact)
    if not artifact.is_file() or _digest(artifact) != receipt.get("artifact_digest"):
        return {"verified": False, "status": "not_tested",
                "artifact_path": str(artifact)}
    if receipt.get("exit_code") != 0:
        return {"verified": False, "status": "tests_failed",
                "artifact_path": str(artifact),
                "exit_code": receipt.get("exit_code")}
    return {"verified": True, "status": "verified",
            "artifact_path": str(artifact),
            "artifact_digest": receipt["artifact_digest"],
            "result_path": receipt.get("result_path"), "exit_code": 0}
