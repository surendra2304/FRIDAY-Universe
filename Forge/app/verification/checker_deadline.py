"""UTP-073: stop waiting for a hung checker without marking passed.

Runs a checker callable under a configured total deadline. A passing
control returns an executed receipt; a hung checker is cancelled at
the deadline and returns a typed timeout receipt carrying the checker
stage, elapsed time and cleanup status, with ``passed=False`` — never
an all-passed status. A verdict over zero executed checks is never
verified/all-passed.
"""

from __future__ import annotations

import asyncio
import time
from typing import Any, Awaitable, Callable, Iterable, Mapping


async def run_checker_with_deadline(
    checker: Callable[[], Awaitable[Any]],
    *,
    stage: str,
    deadline_seconds: float,
) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        result = await asyncio.wait_for(checker(), timeout=deadline_seconds)
    except (asyncio.TimeoutError, TimeoutError):
        return {
            "status": "timeout",
            "passed": False,
            "executed": False,
            "stage": stage,
            "deadline_seconds": deadline_seconds,
            "elapsed_seconds": time.perf_counter() - started,
            "cleanup": "cancelled",
        }
    passed = bool(result.get("passed", True)) if isinstance(result, Mapping) else bool(result)
    return {
        "status": "passed" if passed else "failed",
        "passed": passed,
        "executed": True,
        "stage": stage,
        "deadline_seconds": deadline_seconds,
        "elapsed_seconds": time.perf_counter() - started,
        "cleanup": "not_required",
        "result": result,
    }


def battery_verdict(receipts: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    receipts = list(receipts)
    executed = sum(1 for r in receipts if r.get("executed"))
    failed = sum(1 for r in receipts if not r.get("passed"))
    all_passed = executed > 0 and failed == 0
    return {
        "executed_count": executed,
        "failed_count": failed,
        "all_passed": all_passed,
        "verified": all_passed,
    }
