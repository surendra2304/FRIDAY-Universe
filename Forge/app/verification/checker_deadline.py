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
import math
import time
from typing import Any, Awaitable, Callable, Iterable, Mapping


async def run_checker_with_deadline(
    checker: Callable[[], Awaitable[Any]],
    *,
    stage: str,
    deadline_seconds: float,
) -> dict[str, Any]:
    stage_clean = stage.strip() if isinstance(stage, str) and stage.strip() else None
    try:
        deadline_ok = (not isinstance(deadline_seconds, bool)
                       and isinstance(deadline_seconds, (int, float))
                       and math.isfinite(float(deadline_seconds))
                       and 0 < deadline_seconds <= 3600)
    except OverflowError:
        deadline_ok = False
    if stage_clean is None or not deadline_ok or not callable(checker):
        return {"status":"invalid","passed":False,"executed":False,"stage":stage_clean,"deadline_seconds":deadline_seconds if deadline_ok else None,"elapsed_seconds":0,"cleanup":"not_required"}
    stage = stage_clean
    started = time.perf_counter()
    try:
        awaitable = checker()
    except Exception as exc:
        return {"status":"error","passed":False,"executed":False,"stage":stage,"deadline_seconds":deadline_seconds,"elapsed_seconds":time.perf_counter()-started,"cleanup":"not_required","error":type(exc).__name__}
    if not asyncio.iscoroutine(awaitable):
        return {"status":"invalid","passed":False,"executed":False,"stage":stage,"deadline_seconds":deadline_seconds,"elapsed_seconds":time.perf_counter()-started,"cleanup":"not_required"}
    try:
        result = await asyncio.wait_for(awaitable, timeout=deadline_seconds)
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
    except Exception as exc:
        return {"status":"error","passed":False,"executed":False,"stage":stage,"deadline_seconds":deadline_seconds,"elapsed_seconds":time.perf_counter()-started,"cleanup":"not_required","error":type(exc).__name__}
    passed = (result.get("passed") is True) if isinstance(result, Mapping) else (result is True)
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
    if receipts is None or isinstance(receipts, (str, bytes, Mapping)):
        receipts = []
    else:
        try:
            receipts = [r for r in receipts if isinstance(r, Mapping)]
        except Exception:
            receipts = []
    executed = sum(1 for r in receipts if r.get("executed") is True and r.get("status") in ("passed", "failed"))
    failed = sum(1 for r in receipts if r.get("passed") is not True)
    all_passed = executed > 0 and failed == 0
    return {
        "executed_count": executed,
        "failed_count": failed,
        "all_passed": all_passed,
        "verified": all_passed,
    }
