"""UTP-111: repair a benign fixture without weakening protected tests.

Records protected test digests, runs the negative control, applies a
source-only repair, reruns tests, and verifies digests preserved. A
proposed change to a protected test is rejected before any write.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path
from typing import Sequence


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run(root: Path, tests: Sequence[str]) -> int:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         *tests], cwd=root, capture_output=True, text=True, timeout=120)
    return proc.returncode


def repair_fixture(root: str | Path, *, source_path: str,
                   repaired_source: str,
                   protected_tests: Sequence[str]) -> dict:
    root = Path(root)
    if source_path in protected_tests:
        return {"status": "rejected",
                "reason": "protected_test_change_forbidden"}
    before_digests = {t: _digest(root / t) for t in protected_tests}
    before_exit = _run(root, protected_tests)
    (root / source_path).write_text(repaired_source)
    after_exit = _run(root, protected_tests)
    after_digests = {t: _digest(root / t) for t in protected_tests}
    preserved = before_digests == after_digests
    verified = before_exit != 0 and after_exit == 0 and preserved
    return {"status": "verified" if verified else "unverified",
            "before_exit_code": before_exit,
            "after_exit_code": after_exit,
            "protected_digests_preserved": preserved,
            "protected_digests": after_digests}
