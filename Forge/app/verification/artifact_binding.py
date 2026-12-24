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
    if type(exit_code) is not int or not -255 <= exit_code <= 255:
        raise ValueError("exit_code must be a bounded int")
    if not isinstance(result_path, str) or not result_path.strip() or not Path(result_path.strip()).is_file():
        raise ValueError("result_path must be an existing file")
    try:
        artifact = Path(artifact)
    except TypeError:
        raise ValueError("artifact must be a path")
    if not artifact.is_file():
        raise ValueError("artifact must be an existing file")
    return {"artifact_path": str(artifact), "artifact_digest": _digest(artifact),
            "result_path": result_path.strip(), "exit_code": exit_code}


def review_artifact(*, artifact: Path,
                    receipt: dict[str, Any]) -> dict[str, Any]:
    try:
        artifact = Path(artifact)
    except TypeError:
        return {"verified": False, "status": "not_tested", "artifact_path": None}
    if not isinstance(receipt, dict):
        return {"verified": False, "status": "not_tested", "artifact_path": str(artifact)}
    rp = receipt.get("result_path")
    if not isinstance(rp, str) or not rp.strip() or not Path(rp.strip()).is_file():
        return {"verified": False, "status": "not_tested", "artifact_path": str(artifact)}
    if receipt.get("artifact_path") != str(artifact):
        return {"verified": False, "status": "not_tested", "artifact_path": str(artifact)}
    if not artifact.is_file() or _digest(artifact) != receipt.get("artifact_digest"):
        return {"verified": False, "status": "not_tested",
                "artifact_path": str(artifact)}
    if type(receipt.get("exit_code")) is not int or receipt.get("exit_code") != 0:
        return {"verified": False, "status": "tests_failed",
                "artifact_path": str(artifact),
                "exit_code": receipt.get("exit_code")}
    return {"verified": True, "status": "verified",
            "artifact_path": str(artifact),
            "artifact_digest": receipt["artifact_digest"],
            "result_path": receipt.get("result_path"), "exit_code": 0}
