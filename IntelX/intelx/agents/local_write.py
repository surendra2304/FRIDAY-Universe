"""UTP-143: short-lived local data write failure, no false freshness.

A failed request does not mark the item current or delivered. A
successful retry preserves exactly one record with the actual
(successful-attempt) timestamp. Persistent failure is typed with
bounded retries, never a fake success.
"""

from __future__ import annotations

import copy
import math
from typing import Any, Callable


class TransientWriteError(Exception):
    pass


class LocalWriteStore:
    def __init__(self, *, max_retries: int = 3) -> None:
        if isinstance(max_retries,bool) or not isinstance(max_retries,int) or max_retries < 1:
            raise ValueError("max_retries must be positive")
        self.max_retries = max_retries
        self._records: dict[str, dict[str, Any]] = {}

    def write(
        self,
        item_id: str,
        payload: Any,
        *,
        writer: Callable[[str, Any], None],
        clock: Callable[[], float],
    ) -> dict[str, Any]:
        if not isinstance(item_id, str) or not item_id.strip():
            return {"status": "failed", "error_type": "invalid_item_id",
                    "item_id": item_id, "current": False,
                    "delivered": False, "attempts": 0,
                    "reason": "item_id must be non-blank"}
        item_id = item_id.strip()
        attempts = 0
        last_error: str | None = None
        while attempts < self.max_retries:
            attempts += 1
            try:
                writer(item_id, copy.deepcopy(payload))
            except TransientWriteError as exc:
                last_error = str(exc)
                continue
            except Exception as exc:
                return {"status": "failed",
                        "error_type": "non_transient_write_failure",
                        "item_id": item_id, "current": False,
                        "delivered": False, "attempts": attempts,
                        "reason": type(exc).__name__}
            try:
                timestamp = clock()
            except Exception:
                timestamp = None
            if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
                valid_clock = False
            else:
                try:
                    valid_clock = math.isfinite(float(timestamp))
                except OverflowError:
                    valid_clock = False
            if not valid_clock:
                return {"status": "failed", "error_type": "invalid_clock",
                        "item_id": item_id, "current": False,
                        "delivered": False, "attempts": attempts,
                        "reason": "clock must be finite numeric"}
            record = {"item_id": item_id, "payload": copy.deepcopy(payload),
                      "timestamp": timestamp, "current": True,
                      "delivered": True, "attempts": attempts}
            self._records[item_id] = copy.deepcopy(record)
            return {"status": "written", **copy.deepcopy(record)}
        return {"status": "failed", "error_type": "persistent_write_failure",
                "item_id": item_id, "current": False, "delivered": False,
                "attempts": attempts, "reason": last_error}

    def get(self, item_id: str) -> dict[str, Any] | None:
        if not isinstance(item_id, str) or not item_id.strip():
            return None
        record = self._records.get(item_id.strip())
        return copy.deepcopy(record) if record else None

    def count(self) -> int:
        return len(self._records)
