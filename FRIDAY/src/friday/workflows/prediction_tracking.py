"""Prediction Tracking Workflow for FRIDAY.

Tracks FRIDAY's operational use of Futuris predictions, verifies empirical accuracy upon outcome resolution,
feeds calibration data back into Futuris, and surfaces transparency trends to Surendra:
- Records decision events with associated forecast confidence intervals
- Evaluates whether realized real-world values landed within predicted intervals
- Computes empirical accuracy rate across recent decisions
- Generates user-facing accuracy summary: "Futuris predictions used in your last 15 decisions were accurate 87% of the time"
"""

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from friday.core.logging import get_logger
from friday.core.types import TrustLevel

logger = get_logger("workflows.prediction_tracking")


@dataclass
class DecisionPredictionRecord:
    """Record linking an operational decision to its input forecast and realized outcome."""
    record_id: str
    domain: str  # forge, trading, nexus, sentinel
    decision_description: str
    forecast_id: str
    target_metric: str
    point_estimate: float
    confidence_interval: list[float]  # [lower, upper]
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    resolved: bool = False
    actual_value: float | None = None
    was_accurate: bool | None = None  # True if actual_value landed in confidence_interval
    resolution_time: str | None = None
    trust_level: str = TrustLevel.UNTRUSTED_EXTERNAL.value


class PredictionTrackingWorkflow:
    """Tracks and evaluates prediction utility and empirical accuracy."""

    def __init__(self) -> None:
        self._records: dict[str, DecisionPredictionRecord] = {}
        self._lock = threading.RLock()

    def record_decision_with_forecast(
        self,
        domain: str,
        decision_description: str,
        forecast_id: str,
        target_metric: str,
        point_estimate: float,
        confidence_interval: list[float],
    ) -> str:
        """Records a new operational decision that used a Futuris prediction as input."""
        with self._lock:
            rid = f"rec-pred-{len(self._records)+1:03d}"
            rec = DecisionPredictionRecord(
                record_id=rid,
                domain=domain,
                decision_description=decision_description,
                forecast_id=forecast_id,
                target_metric=target_metric,
                point_estimate=point_estimate,
                confidence_interval=confidence_interval,
            )
            self._records[rid] = rec
            logger.info(f"[PREDICTION_TRACKING] Logged decision '{rid}': {decision_description}")
            return rid

    def resolve_decision_outcome(
        self,
        record_id: str,
        actual_value: float,
    ) -> DecisionPredictionRecord | None:
        """Resolves a decision with realized outcome and determines accuracy."""
        with self._lock:
            rec = self._records.get(record_id)
            if not rec:
                return None

            low, high = rec.confidence_interval
            was_acc = (low <= actual_value <= high)

            rec.resolved = True
            rec.actual_value = actual_value
            rec.was_accurate = was_acc
            rec.resolution_time = datetime.now(timezone.utc).isoformat()

            logger.info(
                f"[PREDICTION_TRACKING] Resolved '{record_id}': Actual={actual_value} "
                f"(Interval=[{low}, {high}] -> Accurate={was_acc})"
            )
            return rec

    def get_accuracy_summary(self, last_n: int = 15) -> dict[str, Any]:
        """Computes empirical accuracy across the last N resolved decisions."""
        with self._lock:
            resolved = [r for r in self._records.values() if r.resolved][-last_n:]
            if not resolved:
                return {
                    "total_evaluated": 0,
                    "accurate_decisions": 0,
                    "accuracy_pct": None,
                    "formatted_summary": "No resolved prediction records; accuracy is not yet measured.",
                    "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
                }

            acc_count = sum(1 for r in resolved if r.was_accurate)
            total = len(resolved)
            pct = round((acc_count / total) * 100.0, 1)

            formatted = f"Futuris predictions used in your last {total} decisions were accurate {pct:.0f}% of the time."
            return {
                "total_evaluated": total,
                "accurate_decisions": acc_count,
                "accuracy_pct": pct,
                "formatted_summary": formatted,
                "trust_level": TrustLevel.UNTRUSTED_EXTERNAL.value,
            }
