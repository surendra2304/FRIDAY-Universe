"""UTP-221: lab completion separate from scoped lesson delivery.

Experiment status is unaffected by delivery failure. Only the
allowed successful scope produces one correlated delivery receipt;
replay returns the same receipt. An unpermitted scope gets no copy.
Unverified delivery remains explicit after the cycle is green;
cycle completion is never counted as receipt.
"""

from __future__ import annotations

from typing import Any


class LabDelivery:
    def __init__(self, experiment_id: str, *, allowed_scope: str) -> None:
        if not isinstance(experiment_id, str) or not experiment_id.strip():
            raise ValueError("experiment_id must be non-blank")
        if not isinstance(allowed_scope, str) or not allowed_scope.strip():
            raise ValueError("allowed_scope must be non-blank")
        self.experiment_id = experiment_id.strip()
        self.allowed_scope = allowed_scope.strip()
        self.experiment_status = "completed"
        self._receipt: dict[str, Any] | None = None
        self.delivery_state = "unverified"

    def deliver(self, *, scope: str, consumer_ok: bool) -> dict[str, Any]:
        scope = scope.strip() if isinstance(scope, str) else scope
        if not isinstance(scope,str) or not scope or scope != self.allowed_scope:
            return {"delivered": False, "receipt": None,
                    "delivery_state": self.delivery_state,
                    "experiment_status": self.experiment_status,
                    "reason": "unpermitted_scope"}
        if consumer_ok is not True:
            self.delivery_state = "unverified"
            return {"delivered": False, "receipt": None,
                    "delivery_state": "unverified",
                    "experiment_status": self.experiment_status,
                    "reason": "delivery_failed"}
        if self._receipt is None:
            self._receipt = {
                "receipt_id": f"receipt-{self.experiment_id}-{scope}",
                "experiment_id": self.experiment_id, "scope": scope}
        self.delivery_state = "verified"
        return {"delivered": True, "receipt": dict(self._receipt),
                "delivery_state": "verified",
                "experiment_status": self.experiment_status,
                "reason": "delivered"}
