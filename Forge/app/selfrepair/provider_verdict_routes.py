"""UTP-179: one provider verdict across every task-read route.

Synthetic fixture only; no webhook traffic leaves the fixture. All
read routes (both detail registrations, poll, and the captured
terminal delivery payload) build their view through the same verdict
function, so a legacy alias cannot omit a present degraded/mock stamp
and no route can display mock or fallback work as clean real work.
Missing proof never borrows a clean result.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping


def provider_verdict(record: Any) -> dict[str, Any]:
    """Typed provider verdict for one synthetic task record."""
    if not isinstance(record, Mapping):
        return {"provider_verdict": "unknown_missing_proof",
                "degraded_stamp": "unknown_record",
                "real_provider": False, "clean": False}
    kind = record.get("provider_kind")
    kind = kind.strip().lower() if isinstance(kind, str) else None
    stamp = record.get("degraded_stamp")
    if isinstance(stamp, str):
        stamp = stamp.strip() or None
    elif stamp is not None:
        stamp = "degraded_stamp_present"
    proof = record.get("proof")
    proof = proof if isinstance(proof, Mapping) else {}
    audit_ok = proof.get("audit_event") is True
    graph_ok = proof.get("graph_result") is True
    if kind == "mock":
        return {"provider_verdict": "mock_not_real",
                "degraded_stamp": stamp or "mock_provider",
                "real_provider": False, "clean": False}
    if kind == "fallback":
        return {"provider_verdict": "real_fallback_degraded",
                "degraded_stamp": stamp or "fallback_provider",
                "real_provider": True, "clean": False}
    if stamp is not None:
        # A present degraded stamp blocks clean on every route and
        # stays marked; it is never omitted or laundered.
        return {"provider_verdict": "real_degraded_stamped",
                "degraded_stamp": stamp,
                "real_provider": kind == "clean", "clean": False}
    if kind == "clean" and audit_ok and graph_ok:
        return {"provider_verdict": "real_clean",
                "degraded_stamp": None,
                "real_provider": True, "clean": True}
    missing = []
    if kind != "clean":
        missing.append("provider_kind")
    if not audit_ok:
        missing.append("audit_event")
    if not graph_ok:
        missing.append("graph_result")
    return {"provider_verdict": "unknown_missing_proof",
            "degraded_stamp": "missing_proof:" + ",".join(missing),
            "real_provider": False, "clean": False}


class ProviderVerdictFixture:
    """Local task store with four read routes over one verdict."""

    def __init__(self) -> None:
        self._tasks: dict[str, Mapping[str, Any]] = {}
        self.webhook_sink: list[dict[str, Any]] = []

    def add(self, record: Mapping[str, Any]) -> dict[str, Any]:
        task_id = record.get("task_id") if isinstance(record, Mapping) else None
        if not isinstance(task_id, str) or not task_id.strip():
            return {"accepted": False, "reason": "invalid_task_id"}
        task_id = task_id.strip()
        if task_id in self._tasks:
            return {"accepted": False, "reason": "duplicate_task"}
        self._tasks[task_id] = copy.deepcopy(dict(record))
        return {"accepted": True, "task_id": task_id}

    def _view(self, task_id: Any, route: str) -> dict[str, Any]:
        record = self._tasks.get(task_id.strip()) \
            if isinstance(task_id, str) else None
        if record is None:
            return {"route": route, "task_id": task_id,
                    "status": "unknown_task",
                    **provider_verdict(None)}
        return {"route": route, "task_id": task_id,
                "status": record.get("status", "terminal"),
                **provider_verdict(record)}

    def detail(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "detail")

    def detail_legacy_alias(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "detail_legacy_alias")

    def poll(self, task_id: Any) -> dict[str, Any]:
        return self._view(task_id, "poll")

    def terminal_delivery(self, task_id: Any) -> dict[str, Any]:
        payload = self._view(task_id, "terminal_delivery")
        self.webhook_sink.append(dict(payload))
        return payload

    def all_routes(self, task_id: Any) -> dict[str, dict[str, Any]]:
        return {
            "detail": self.detail(task_id),
            "detail_legacy_alias": self.detail_legacy_alias(task_id),
            "poll": self.poll(task_id),
            "terminal_delivery": self.terminal_delivery(task_id),
        }
