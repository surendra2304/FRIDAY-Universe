import hashlib
import logging
import math
import threading
from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    """Timezone-aware UTC now (never a naive timestamp)."""
    return datetime.now(UTC)


logger = logging.getLogger("cortex-experimentation")


class ExperimentStatus(str, Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    CONCLUDED = "CONCLUDED"
    ARCHIVED = "ARCHIVED"


class ExperimentVariant(BaseModel):
    id: str
    name: str
    weight: float = 0.5  # Traffic allocation ratio
    payload: dict[str, Any] = Field(default_factory=dict)
    visitors_count: int = 0
    conversions_count: int = 0
    revenue_total: float = 0.0


class ExperimentDefinition(BaseModel):
    id: str
    name: str
    hypothesis: str
    target_page: str = "/"
    primary_metric: str = "conversion_rate"
    variants: list[ExperimentVariant] = Field(default_factory=list)
    min_sample_size: int = 100
    status: ExperimentStatus = ExperimentStatus.ACTIVE
    winner_variant_id: str | None = None
    # Legacy/unscoped definitions are not eligible for administrative conclusion.
    tenant_id: str | None = None
    control_variant_id: str | None = None
    concluded_by: str | None = None
    concluded_at: datetime | None = None
    conclusion_evidence: dict[str, Any] | None = None
    created_at: datetime = Field(default_factory=_utcnow)


class ExperimentConclusionError(Exception):
    def __init__(self, code: str, status_code: int = 409):
        super().__init__(code)
        self.code = code
        self.status_code = status_code


class ExperimentationEngine:
    """
    Production A/B Testing & Personalization Engine per CORTEX spec section 9:
    - Deterministic sticky variant assignment via MD5 hash of visitor_id + experiment_id
    - Real-time conversion and engagement metric tracking per variant
    - Statistical significance calculation using two-proportion z-test (p < 0.05 / z > 1.96)
    - Dynamic rule-based personalization and recommendation scoring
    """

    def __init__(self) -> None:
        self.experiments: dict[str, ExperimentDefinition] = {}
        self._conclusion_lock = threading.RLock()
        self._conclusions: dict[tuple[str, str], tuple[ExperimentDefinition, dict[str, Any]]] = {}

    def conclude_scoped_experiment(
        self, experiment_id: str, winning_variant_id: str, *, tenant_id: str, actor: str,
    ) -> dict[str, Any]:
        """Conclude stored statistics, not a deployment or traffic promotion."""
        if (not isinstance(tenant_id, str) or not tenant_id.strip()
            or tenant_id in {"tenant_default", "system"}
            or not isinstance(actor, str) or not actor.strip()):
            raise ExperimentConclusionError("explicit_tenant_admin_required", 403)
        with self._conclusion_lock:
            exp = self.experiments.get(experiment_id)
            # Same response for nonexistent, legacy-unscoped and foreign records.
            if not exp or not exp.tenant_id or exp.tenant_id != tenant_id or exp.id != experiment_id:
                raise ExperimentConclusionError("experiment_not_found", 404)
            receipt_key = (tenant_id, experiment_id)
            if exp.status == ExperimentStatus.CONCLUDED:
                stored = self._conclusions.get(receipt_key)
                if (stored is not None and stored[0] is exp
                    and stored[1]["winning_variant"] == winning_variant_id
                    and exp.winner_variant_id == winning_variant_id):
                    receipt = stored[1]
                    return {**receipt, "evidence": dict(receipt["evidence"]), "idempotent_replay": True}
                raise ExperimentConclusionError("experiment_already_concluded_or_unverified")
            if exp.status != ExperimentStatus.ACTIVE:
                raise ExperimentConclusionError("experiment_not_active")
            if len(exp.variants) != 2 or len({v.id for v in exp.variants}) != 2 or not exp.control_variant_id:
                raise ExperimentConclusionError("two_arm_control_binding_required")
            control = next((v for v in exp.variants if v.id == exp.control_variant_id), None)
            if control is None:
                raise ExperimentConclusionError("two_arm_control_binding_required")
            treatment = next(v for v in exp.variants if v is not control)
            if winning_variant_id != treatment.id:
                raise ExperimentConclusionError("requested_variant_is_not_eligible_treatment")
            if exp.primary_metric != "conversion_rate":
                raise ExperimentConclusionError("unsupported_primary_metric")
            if type(exp.min_sample_size) is not int or exp.min_sample_size < 1:
                raise ExperimentConclusionError("invalid_sample_target")
            if any(
                type(v.visitors_count) is not int or type(v.conversions_count) is not int
                or not 0 <= v.conversions_count <= v.visitors_count
                for v in (control, treatment)
            ):
                raise ExperimentConclusionError("invalid_observation_counts")
            if min(control.visitors_count, treatment.visitors_count) < max(10, exp.min_sample_size):
                raise ExperimentConclusionError("insufficient_samples")
            n1, n2 = control.visitors_count, treatment.visitors_count
            x1, x2 = control.conversions_count, treatment.conversions_count
            pooled = (x1 + x2) / (n1 + n2)
            if min(n1*pooled, n2*pooled, n1*(1-pooled), n2*(1-pooled)) < 5:
                raise ExperimentConclusionError("sparse_observations")
            if x2 / n2 <= x1 / n1:
                raise ExperimentConclusionError("treatment_not_better")
            # Use raw statistical evidence; rounded display numbers must not
            # convert an ambiguous threshold into a positive decision.
            se = math.sqrt(pooled * (1-pooled) * (1/n1 + 1/n2))
            z = (x2/n2 - x1/n1) / se
            p = math.erfc(abs(z) / math.sqrt(2))
            if p >= 0.05:
                raise ExperimentConclusionError("no_significant_difference")
            exp.winner_variant_id = treatment.id
            exp.conclusion_evidence = {
                "control_variant_id": control.id, "treatment_variant_id": treatment.id,
                "control_visitors": n1, "control_conversions": x1,
                "treatment_visitors": n2, "treatment_conversions": x2,
                "p_value": p, "significance_threshold": 0.05,
                "min_sample_size_per_variant": exp.min_sample_size,
                "method": "fixed_two_proportion_z_test",
            }
            exp.concluded_by = actor
            exp.concluded_at = _utcnow()
            exp.status = ExperimentStatus.CONCLUDED
            receipt = self._conclusion_receipt(exp, idempotent=False)
            self._conclusions[receipt_key] = (exp, receipt)
            return {**receipt, "evidence": dict(receipt["evidence"])}

    @staticmethod
    def _conclusion_receipt(exp: ExperimentDefinition, *, idempotent: bool) -> dict[str, Any]:
        return {
            "status": "concluded",
            "experiment_id": exp.id,
            "winning_variant": exp.winner_variant_id,
            "tenant_id": exp.tenant_id,
            "concluded_by": exp.concluded_by,
            "concluded_at": exp.concluded_at.isoformat() if exp.concluded_at else None,
            "idempotent_replay": idempotent,
            "evidence": dict(exp.conclusion_evidence or {}),
            "state_scope": "process_local",
            "durable": False,
            "deployment_performed": False,
            "traffic_promotion_performed": False,
            "approval_verified": False,
        }

    def assign_variant(self, visitor_id: str, experiment: ExperimentDefinition) -> ExperimentVariant:
        """Deterministically assign variant based on visitor_id hash."""
        if not experiment.variants:
            raise ValueError("Experiment has no variants defined.")

        hash_input = f"{experiment.id}:{visitor_id}".encode()
        hash_val = int(hashlib.md5(str(hash_input).encode()).hexdigest(), 16) % 100

        cumulative = 0.0
        for variant in experiment.variants:
            cumulative += variant.weight * 100
            if hash_val < cumulative:
                return variant

        return experiment.variants[0]

    def calculate_significance(self, control: ExperimentVariant, treatment: ExperimentVariant) -> dict[str, Any]:
        """Calculates two-proportion z-test for conversion rate difference."""
        n1 = control.visitors_count
        n2 = treatment.visitors_count
        x1 = control.conversions_count
        x2 = treatment.conversions_count

        if n1 < 10 or n2 < 10:
            return {
                "statistically_significant": False,
                "p_value": 1.0,
                "z_score": 0.0,
                "confidence_pct": 0.0,
                "reason": "Insufficient sample size (minimum 10 per variant required)",
            }

        p1 = x1 / n1
        p2 = x2 / n2
        p_pool = (x1 + x2) / (n1 + n2)

        se = math.sqrt(p_pool * (1 - p_pool) * ((1 / n1) + (1 / n2)))
        if se == 0:
            return {
                "statistically_significant": False,
                "p_value": 1.0,
                "z_score": 0.0,
                "confidence_pct": 0.0,
                "reason": "Standard error is zero",
            }

        z_score = (p2 - p1) / se
        # Approximate two-tailed p-value
        p_value = 2 * (1 - 0.5 * (1 + math.erf(abs(z_score) / math.sqrt(2))))
        is_significant = abs(z_score) >= 1.96 and p_value < 0.05

        return {
            "statistically_significant": is_significant,
            "z_score": round(z_score, 4),
            "p_value": round(p_value, 4),
            "confidence_pct": round((1 - p_value) * 100, 2),
            "control_cr": round(p1 * 100, 2),
            "treatment_cr": round(p2 * 100, 2),
            "relative_lift_pct": round(((p2 - p1) / max(p1, 0.0001)) * 100, 2),
        }

    def evaluate_personalization_rules(
        self, visitor_traits: dict[str, Any], page_path: str, rules: list[dict[str, Any]]
    ) -> dict[str, Any] | None:
        """Matches visitor context (device, segment, source) to dynamic content variants."""
        for rule in rules:
            target_segment = rule.get("segment")
            target_device = rule.get("device")
            target_path = rule.get("path")

            if target_path and target_path != page_path:
                continue
            if target_segment and visitor_traits.get("segment") != target_segment:
                continue
            if target_device and visitor_traits.get("device") != target_device:
                continue

            return rule.get("experience_payload")

        return None


global_experiment_engine = ExperimentationEngine()
