"""UTP-126: one local check receipt per scheduled assessment.

Exactly one logical execution per due slot: re-running a slot returns
the original receipt without executing again. A blocked fixture has
no fabricated successful assessment or alert. Output distinguishes
due, pending, executed and delivered states.
"""

from __future__ import annotations

from typing import Any, Callable
import math
import copy


class BlockedAssessment(Exception):
    pass


class AssessmentScheduler:
    def __init__(self) -> None:
        self._slots: dict[str, dict[str, Any]] = {}
        self.executions = 0

    @staticmethod
    def _valid_time(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        try:
            return math.isfinite(float(v))
        except OverflowError:
            return False

    def schedule(self, slot_id: str, *, due_at: float) -> dict[str, Any]:
        if not isinstance(slot_id, str) or not slot_id.strip() \
                or not self._valid_time(due_at):
            return {"slot_id": slot_id, "due_at": due_at,
                    "state": "invalid", "receipt": None}
        slot_id = slot_id.strip()
        slot = self._slots.setdefault(
            slot_id, {"slot_id": slot_id, "due_at": due_at,
                      "state": "pending", "receipt": None})
        return copy.deepcopy(slot)

    def status(self, slot_id: str, *, now: float) -> str:
        if not isinstance(slot_id, str) or not slot_id.strip() \
                or not self._valid_time(now):
            return "invalid"
        slot = self._slots.get(slot_id.strip())
        if slot is None:
            return "invalid"
        if slot["state"] in ("executed", "delivered", "blocked"):
            return slot["state"]
        return "due" if now >= slot["due_at"] else "pending"

    def run_due(
        self,
        slot_id: str,
        *,
        now: float,
        check: Callable[[], Any],
        deliver: Callable[[dict[str, Any]], Any] | None = None,
    ) -> dict[str, Any]:
        if not isinstance(slot_id, str) or not slot_id.strip() \
                or not self._valid_time(now):
            return {"slot_id": slot_id, "state": "invalid",
                    "assessment": None, "alert": None, "executions": 0}
        slot_id = slot_id.strip()
        slot = self._slots.get(slot_id)
        if slot is None:
            return {"slot_id": slot_id, "state": "invalid",
                    "assessment": None, "alert": None, "executions": 0}
        if slot["receipt"] is not None:
            return copy.deepcopy(slot["receipt"])
        if now < slot["due_at"]:
            return {"slot_id": slot_id, "state": "pending",
                    "assessment": None, "alert": None, "executions": 0}
        self.executions += 1
        try:
            assessment = check()
        except BlockedAssessment as exc:
            receipt = {"slot_id": slot_id, "state": "blocked",
                       "assessment": None, "alert": None,
                       "reason": type(exc).__name__, "executions": 1}
            slot["state"] = "blocked"
            slot["receipt"] = copy.deepcopy(receipt)
            return copy.deepcopy(receipt)
        except Exception as exc:
            receipt = {"slot_id": slot_id, "state": "blocked",
                       "assessment": None, "alert": None,
                       "reason": type(exc).__name__, "executions": 1}
            slot["state"] = "blocked"
            slot["receipt"] = copy.deepcopy(receipt)
            return copy.deepcopy(receipt)
        receipt = {"slot_id": slot_id, "state": "executed",
                   "assessment": assessment, "alert": None,
                   "executions": 1}
        slot["state"] = "executed"
        slot["receipt"] = copy.deepcopy(receipt)
        if deliver is not None:
            try:
                deliver(copy.deepcopy(receipt))
            except Exception as exc:
                receipt["state"] = "executed"
                receipt["delivery_error"] = type(exc).__name__
                slot["receipt"] = copy.deepcopy(receipt)
                return copy.deepcopy(receipt)
            receipt["state"] = "delivered"
            slot["state"] = "delivered"
            slot["receipt"] = copy.deepcopy(receipt)
        return copy.deepcopy(receipt)
