"""DecisionSupport: Advisory implications and action suggestions WITHOUT execution authority.

ARCHITECTURAL SAFETY BOUNDARY:
This module translates probabilistic forecasts into decision-relevant operational advice.
Prediction does NOT equal authorization. This module contains ZERO execution paths, ZERO connectors,
and ZERO HTTP/webhook communication capabilities. All output suggestions are strictly advisory and
require human/governance approval for execution.
"""

from datetime import datetime, timedelta, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator

from futuris.core.schemas import Forecast


class AuthorizationViolationError(RuntimeError):
    """Raised when an unauthorized direct execution is attempted from a forecast."""

    pass


DANGEROUS_COMMAND_PATTERNS = [
    "bash",
    "sh",
    "sudo",
    "rm ",
    "kubectl",
    "terraform",
    "curl",
    "wget",
    "docker",
    "chmod",
    "iptables",
    "systemctl",
    "deploy",
    "patch_website",
    "apply_mitigation",
    "exec",
    "eval",
    "reboot",
    "shutdown",
]


def validate_prediction_authorization_separation(action_or_command: str) -> None:
    """Ensure a prediction can never execute mitigations, commands or site changes."""
    lower_cmd = action_or_command.lower()
    for pattern in DANGEROUS_COMMAND_PATTERNS:
        if pattern in lower_cmd:
            raise AuthorizationViolationError(
                "Prediction is not authorization: direct execution of '{pattern}' is strictly "
                    "forbidden."
            )


class ActionSuggestion(BaseModel):
    """Advisory recommendation for human operators with hardcoded requires_approval."""

    suggestion_id: UUID = Field(default_factory=uuid4)
    action_type: str
    target: str
    rationale: str
    estimated_mitigation_effect: str
    requires_approval: bool = True  # Hardcoded structural safety gate
    is_actionable_authorization: bool = False
    executable_commands: list[str] = Field(default_factory=list)
    prediction_is_not_authorization: bool = True
    recommended_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("executable_commands")
    @classmethod
    def validate_no_commands(cls, v: list[str]) -> list[str]:
        if v:
            raise AuthorizationViolationError(
                "Invariant violation: ActionSuggestion cannot contain executable commands."
            )
        return v


class DecisionImplication(BaseModel):
    """Decision context translating probability and drivers into urgency and watch lists."""

    target: str
    forecast_id: UUID
    urgency: Literal["now", "today", "this_week", "monitor"]
    expected_impact: str
    key_uncertainties: list[str]
    watch_list: list[str]  # Top sensitive drivers to monitor closely
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class DecisionSupport:
    """Produces decision implications and approval-gated action suggestions from forecasts."""

    def implications(
        self,
        forecast: Forecast,
        capacity_threshold: float = 4000.0,
    ) -> DecisionImplication:
        """Derive decision urgency, impact estimation, and driver watch lists."""
        prob = forecast.probability
        checkout_capacity = forecast.target == "service:checkout:capacity_exceedance_24h"
        time_to_expiry = forecast.expires_at - forecast.as_of

        # Urgency rules are specific to the checkout-capacity forecast.
        # A missing probability is unknown, not evidence of zero risk.
        if not checkout_capacity or prob is None:
            urgency = "monitor"
        elif prob >= 0.75 and time_to_expiry <= timedelta(hours=6):
            urgency = "now"
        elif prob >= 0.50 and time_to_expiry <= timedelta(hours=24):
            urgency = "today"
        elif prob >= 0.30:
            urgency = "this_week"
        else:
            urgency = "monitor"

        # Translate only the metric for which this rule has a defined unit
        # and threshold. Other targets have different meanings and scales.
        if prob is None:
            impact_desc = (
                "Event probability unavailable; risk cannot be assessed from this forecast. "
                f"Stored point estimate {forecast.prediction:g}, interval "
                f"{forecast.range_lower:g} to {forecast.range_upper:g}."
            )
        elif not checkout_capacity:
            impact_desc = (
                f"Forecast event probability {prob * 100:.0f}%. "
                f"Stored point estimate {forecast.prediction:g}, interval "
                f"{forecast.range_lower:g} to {forecast.range_upper:g}. "
                "Operational impact requires target-specific evidence."
            )
        elif prob >= 0.50:
            expected_shortfall = max(0.0, forecast.prediction - capacity_threshold)
            impact_desc = (
                f"High risk ({prob * 100:.0f}% forecast chance) of capacity breach. Modelled demand "
                f"reaches {forecast.prediction:.0f} vs threshold {capacity_threshold:.0f} "
                f"(shortfall ~{expected_shortfall:.0f} rpm)."
            )
        else:
            impact_desc = (
                f"Moderate/Low forecast risk ({prob * 100:.0f}% chance). Modelled demand interval "
                f"{forecast.range_lower:.0f} - {forecast.range_upper:.0f} rpm; "
                "this is a projection, not a verified safe operating envelope."
            )

        # 3. Watch List from top drivers
        if forecast.drivers:
            watch_list = [d.name for d in forecast.drivers[:2]]
        else:
            watch_list = ["traffic_volume"] if checkout_capacity else []

        # 4. Key Uncertainties
        uncertainties = list(forecast.assumptions)
        if forecast.confidence == "low":
            uncertainties.append("Model confidence is low due to sample sparsity or variance.")

        return DecisionImplication(
            target=forecast.target,
            forecast_id=forecast.forecast_id,
            urgency=urgency,
            expected_impact=impact_desc,
            key_uncertainties=uncertainties,
            watch_list=watch_list,
        )

    def recommendations(
        self,
        forecast: Forecast,
        policy_config: dict[str, list[str]] | None = None,
    ) -> list[ActionSuggestion]:
        """Generate advisory action suggestions. All high-impact items require approval."""
        _ = policy_config
        prob = forecast.probability
        suggestions: list[ActionSuggestion] = []

        if prob is None or forecast.target != "service:checkout:capacity_exceedance_24h":
            return [
                ActionSuggestion(
                    action_type="review_forecast_evidence",
                    target=forecast.target,
                    rationale=(
                        "Event probability is unavailable; do not infer zero risk."
                        if prob is None else
                        "No target-specific operational recommendation rule is available."
                    ),
                    estimated_mitigation_effect="Not estimated from this forecast.",
                    requires_approval=False,
                )
            ]

        if prob >= 0.60:
            suggestions.append(
                ActionSuggestion(
                    action_type="scale_capacity",
                    target=forecast.target,
                    rationale=f"Forecast exceedance is {prob * 100:.1f}%. Evaluate whether additional capacity could absorb the projected peak.",
                    estimated_mitigation_effect="Not estimated from this forecast; requires validation.",
                    requires_approval=True,
                )
            )
            suggestions.append(
                ActionSuggestion(
                    action_type="enable_traffic_shedding_policy",
                    target=forecast.target,
                    rationale="Review a non-critical rate-limiting policy against measured load before approval.",
                    estimated_mitigation_effect="Not estimated from this forecast; requires validation.",
                    requires_approval=True,
                )
            )
        elif prob >= 0.30:
            suggestions.append(
                ActionSuggestion(
                    action_type="prepare_warm_standby",
                    target=forecast.target,
                    rationale="Moderate forecast spike risk. Evaluate whether pre-warming would reduce spin-up latency.",
                    estimated_mitigation_effect="Not estimated from this forecast; requires validation.",
                    requires_approval=True,
                )
            )
        else:
            suggestions.append(
                ActionSuggestion(
                    action_type="continue_monitoring",
                    target=forecast.target,
                    rationale="Forecast probability is below the advisory threshold; continue monitoring.",
                    estimated_mitigation_effect="N/A",
                    requires_approval=False,
                )
            )

        return suggestions


decision_support = DecisionSupport()
