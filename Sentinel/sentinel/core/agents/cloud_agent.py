"""Cloud Security Agent for Sentinel.

Coordinates offline read-only cloud posture reports across AWS, Azure, and GCP.
These adapters do not contact providers; their hypothetical findings must not
enter the verified finding ledger.
"""

from typing import Any

from sentinel.core.agents.base import AgentReport, BaseAgent
from sentinel.core.models import (
    Policy,
    Scope,
    TargetSet,
    Task,
)


class CloudAgent(BaseAgent):
    """Specialized autonomous agent for Cloud Security Posture Management (CSPM)."""

    @property
    def name(self) -> str:
        return "cloud_agent"

    @property
    def domain(self) -> str:
        return "cloud_security"

    @property
    def capabilities(self) -> list[str]:
        return [
            "cloud.aws_inventory",
            "cloud.aws_posture_assess",
            "cloud.azure_inventory",
            "cloud.azure_posture_assess",
            "cloud.gcp_inventory",
            "cloud.gcp_posture_assess",
        ]

    async def analyze(
        self,
        task: Task,
        target_set: TargetSet,
        scope: Scope,
        policy: Policy,
        available_evidence: list[dict[str, Any]],
        working_memory: dict[str, Any],
    ) -> AgentReport:
        report = AgentReport(
            agent_name=self.name,
            task_id=task.id,
            reasoning=(
                "Offline cloud posture evaluation only; no AWS, Azure, or GCP "
                "provider was contacted or verified. Hypothetical findings remain "
                "in source evidence and are not promoted to verified observations."
            ),
        )

        for evi in available_evidence:
            report.evidence_refs.append(evi["id"])
            # The three current cloud adapters have no provider SDK connection.
            # Even a payload claiming live_cloud_verified=True is untrusted
            # until a separate authenticated, scoped SDK evidence path exists.
            # Keep the evidence references but do not manufacture findings.

        return report
