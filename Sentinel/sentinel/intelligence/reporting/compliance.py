"""SOC2, ISO 27001, and PCI-DSS Compliance Framework Mapping and Evidence Exporters."""

from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from typing import Any

from pydantic import BaseModel, Field


class ComplianceControl(BaseModel):
    control_id: str
    framework: str  # SOC2 | ISO27001 | PCI-DSS
    title: str
    description: str
    sentinel_capability: str
    status: str  # COMPLIANT | GAP_DETECTED | NOT_ASSESSED
    evidence_references: list[str] = Field(default_factory=list)


class ComplianceReport(BaseModel):
    report_id: str
    framework: str
    tenant_id: str
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    controls: list[ComplianceControl] = Field(default_factory=list)
    compliance_score: float | None = None
    assessment_status: str = "not_assessed"
    unmapped_findings_count: int = 0


class ComplianceReportingService:
    """Generates compliance-ready mapping frameworks and SOC2 audit exports."""

    @staticmethod
    def generate_compliance_report(framework: str, tenant_id: str, findings: list[dict[str, Any]]) -> ComplianceReport:
        fw_upper = framework.upper()
        controls = []

        if fw_upper == "SOC2":
            controls = [
                ComplianceControl(
                    control_id="CC6.1",
                    framework="SOC2",
                    title="Logical Access & Perimeter Protection",
                    description="The entity implements logical access security measures over infrastructure.",
                    sentinel_capability="network.perimeter_scan & web.header_audit",
                    status="NOT_ASSESSED",
                ),
                ComplianceControl(
                    control_id="CC7.1",
                    framework="SOC2",
                    title="Vulnerability Detection & Management",
                    description="Vulnerability assessments are performed on infrastructure.",
                    sentinel_capability="cve.sync & finding_engine",
                    status="NOT_ASSESSED",
                ),
            ]
        elif fw_upper == "ISO27001":
            controls = [
                ComplianceControl(
                    control_id="A.12.6.1",
                    framework="ISO27001",
                    title="Management of Technical Vulnerabilities",
                    description="Information about technical vulnerabilities of information systems being used is obtained in a timely fashion.",
                    sentinel_capability="intelx.threat_research & cve.sync",
                    status="NOT_ASSESSED",
                )
            ]
        elif fw_upper == "PCI-DSS":
            controls = [
                ComplianceControl(
                    control_id="Req-11.2",
                    framework="PCI-DSS",
                    title="Regular Vulnerability Scans of Cardholder Data Environment",
                    description="Perform internal and external network vulnerability scans at least quarterly.",
                    sentinel_capability="continuous.monitoring & network.port_scan",
                    status="NOT_ASSESSED",
                )
            ]

        else:
            raise ValueError(f"Unsupported compliance framework: {framework}")

        # A list of unmapped findings is not a completed control assessment.
        # No control-specific evidence, test result, or attestation was supplied.
        # Do not fabricate passes, gaps, evidence IDs, or compliance percentages.

        return ComplianceReport(
            report_id=f"comp-{fw_upper.lower()}-{int(datetime.now(UTC).timestamp())}",
            framework=fw_upper,
            tenant_id=tenant_id,
            controls=controls,
            unmapped_findings_count=len(findings),
        )


compliance_reporting_service = ComplianceReportingService()
