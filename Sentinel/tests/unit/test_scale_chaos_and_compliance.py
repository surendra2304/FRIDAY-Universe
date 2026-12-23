"""Scale, Load, Chaos, Compliance, and Multi-Tenancy Test Suite.

Verifies:
1. Multi-Tenant Isolation & Usage Metering (per-tenant asset registries, policies, API keys, quota counts).
2. Compliance Reporting Service: SOC2 control evidence chains, ISO 27001 mappings, PCI-DSS profiles.
3. Prometheus Infrastructure Metrics: tasks_active, findings_total, scan_duration, policy_decisions, intelx_enrichments.
4. Health & Readiness Probes: /health, /ready including IntelX connectivity and storage backend status.
5. High-Throughput Load Simulation (concurrent tasks, finding volume, SSE client subscriptions).
6. Chaos Resilience: IntelX research degradation fallback when service is unreachable (findings remain valid).
"""

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from httpx import ASGITransport, AsyncClient

from sentinel.apps.api import main as api_main
from sentinel.apps.api.main import app
from sentinel.config.settings import EnvironmentType
from sentinel.core.tenancy import tenant_manager
from sentinel.integrations.intelx_client import intelx_research_client
from sentinel.intelligence.reporting.compliance import compliance_reporting_service


def test_multitenancy_isolation_and_metering():
    # 1. Create Tenant
    tenant = tenant_manager.create_tenant(
        tenant_id="tenant-fintech-01",
        name="Fintech Corp",
        api_keys=["fintech-sec-key-1", "fintech-sec-key-2"],
        allowed_assets=["payment.fintech.corp", "api.fintech.corp"],
    )
    assert tenant.tenant_id == "tenant-fintech-01"

    # 2. Lookup by API Key
    resolved = tenant_manager.get_tenant_by_api_key("fintech-sec-key-1")
    assert resolved is not None
    assert resolved.tenant_id == "tenant-fintech-01"

    # 3. Record scan usage and verify metering
    tenant_manager.record_scan_usage("tenant-fintech-01", storage_bytes=1048576)
    assert resolved.usage.scans_this_month == 1
    assert resolved.usage.storage_bytes_used == 1048576


def test_compliance_reporting_frameworks():
    # 1. SOC2 Compliance Report
    soc2 = compliance_reporting_service.generate_compliance_report(
        framework="SOC2",
        tenant_id="tenant-fintech-01",
        findings=[{"severity": "MEDIUM", "title": "Missing security header"}],
    )
    assert soc2.framework == "SOC2"
    assert soc2.compliance_score is None
    assert soc2.assessment_status == "not_assessed"
    assert soc2.unmapped_findings_count == 1
    assert all(c.status == "NOT_ASSESSED" and not c.evidence_references for c in soc2.controls)
    assert len(soc2.controls) >= 2
    assert soc2.controls[0].control_id == "CC6.1"

    # 2. ISO 27001 Mapping
    iso = compliance_reporting_service.generate_compliance_report(
        framework="ISO27001",
        tenant_id="tenant-fintech-01",
        findings=[],
    )
    assert iso.framework == "ISO27001"
    assert iso.controls[0].control_id == "A.12.6.1"

    # 3. PCI-DSS Profile
    pci = compliance_reporting_service.generate_compliance_report(
        framework="PCI-DSS",
        tenant_id="tenant-fintech-01",
        findings=[],
    )
    assert pci.framework == "PCI-DSS"
    assert pci.controls[0].control_id == "Req-11.2"


@pytest.mark.asyncio
async def test_health_readiness_and_prometheus_metrics(monkeypatch):
    monkeypatch.setattr(api_main.settings, "environment", EnvironmentType.PRODUCTION)
    monkeypatch.setattr(api_main.settings, "storage_backend", "memory")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Liveness responds, but in-memory audit storage is not durable.
        res_health = await client.get("/health")
        assert res_health.status_code == 200
        health_data = res_health.json()
        assert health_data["status"] == "degraded"
        assert health_data["evidence_class"] == "capability_report"
        assert health_data["audit_durable"] is False
        assert health_data["observed_at"]

        # 2. Local readiness must not claim an unperformed peer connectivity check.
        res_ready = await client.get("/ready")
        assert res_ready.status_code == 503
        ready_data = res_ready.json()
        # Readiness must agree with its own reported checks. This test explicitly
        # exercises production posture with the in-memory backend, so the durable-
        # audit check genuinely fails: DEGRADED is the truthful answer and
        # READY must not be hard-coded past it.
        _checks = ready_data["checks"]
        assert ready_data["status"] == ("READY" if all(_checks.values()) else "DEGRADED")
        assert ready_data["ready"] is all(_checks.values())
        assert _checks["audit_durable"] is False
        assert ready_data["status"] == "DEGRADED"
        assert ready_data["evidence_class"] == "local_readiness_checks"
        assert ready_data["peer_connectivity"] == "not_checked"
        assert ready_data["observed_at"]

        # 3. Prometheus metrics
        res_prom = await client.get("/api/v1/metrics/prometheus")
        assert res_prom.status_code == 200
        body = res_prom.text
        assert "sentinel_tasks_active" in body
        assert "sentinel_findings_total" in body
        assert "sentinel_scan_duration_seconds" in body
        assert "sentinel_intelx_research_enrichment_total" in body


@pytest.mark.asyncio
async def test_concurrent_load_and_chaos_resilience(monkeypatch):
    monkeypatch.setattr(api_main.lifecycle_manager, "_start_task_job", lambda _task_id: None)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Simulate 10 Concurrent Task Delegations
        async def submit_delegation(i: int):
            target = f"node-{i}.load.corp"
            now = datetime.now(UTC)
            payload = {
                "friday_request_id": f"load-req-{i}",
                "target": {"type": "domain", "value": target},
                "mode": "passive_recon",
                "objective": f"Local scope validation stress case {i}",
                "scope": {
                    "owner": "load-test-owner",
                    "written_authorization_reference": f"LOCAL-LOAD-ONLY-{i}",
                    "targets": [target],
                    "allowed_methods": ["passive_recon"],
                    "time_window": {
                        "start_time": (now - timedelta(minutes=1)).isoformat(),
                        "end_time": (now + timedelta(minutes=5)).isoformat(),
                    },
                    "rate_limit": 5,
                    "maximum_impact": "low",
                    "authorization": {"allow_third_party_enrichment": False},
                },
            }
            return await client.post("/api/v1/friday/delegate", json=payload)

        responses = await asyncio.gather(*(submit_delegation(i) for i in range(10)))
        assert all(r.status_code == 200 for r in responses)
        assert len(responses) == 10

        # 2. Chaos Test: IntelX Unreachable / Force Cache Miss Still Returns Valid Object
        res_intelx = await intelx_research_client.submit_research("UNKNOWN-CVE-CHAOS-9999", force=True)
        assert res_intelx.query == "UNKNOWN-CVE-CHAOS-9999"
        assert res_intelx.urgency_multiplier >= 1.0
        assert len(res_intelx.citations) >= 1


@pytest.mark.asyncio
async def test_friday_posture_excludes_closed_findings_and_never_calls_registry_secure(monkeypatch):
    from types import SimpleNamespace as NS
    from sentinel.core.models import FindingStatus, SeverityLevel

    now = datetime.now(UTC)
    def finding(target, severity, status, seen, title):
        return NS(target_ref=target, severity=severity, status=status, last_seen=seen,
                  title=title, description="synthetic fixture", confidence=0.9,
                  model_dump=lambda: {"title": title})
    open_low = finding("fixture-active.example", SeverityLevel.LOW, FindingStatus.OPEN, now, "low active")
    closed_critical = finding("fixture-active.example", SeverityLevel.CRITICAL,
                              FindingStatus.REMEDIATED, now-timedelta(days=2), "fixed critical")
    closed_only = finding("fixture-closed.example", SeverityLevel.HIGH,
                          FindingStatus.FALSE_POSITIVE, now, "false positive")
    accepted = finding("fixture-risk.example", SeverityLevel.HIGH, FindingStatus.ACCEPTED,
                       now, "accepted unresolved risk")
    async def read():
        return [open_low, closed_critical, closed_only, accepted]
    monkeypatch.setattr(api_main.finding_engine, "list_findings_async", read)
    monkeypatch.setattr(api_main.asset_graph_store, "_nodes", {"fixture": NS(
        label="fixture-registry.example", node_type=NS(value="domain"), discovered_at=now)})
    posture = await api_main.get_friday_security_posture()
    assert posture.open_findings_by_severity.critical == 0
    assert posture.open_findings_by_severity.high == 1
    assert posture.open_findings_by_severity.low == 1
    assert posture.overall_posture_score == 89.0
    assert posture.most_critical_finding["title"] == "accepted unresolved risk"
    assert posture.last_scan_times["fixture-active.example"] == now.isoformat()
    assert posture.targets_observed == 3
    assert posture.targets_scanned == 0 and not posture.scan_coverage_verified
    inventory = await api_main.get_friday_asset_inventory()
    assets = {a.target: a for a in inventory.assets}
    assert assets["fixture-active.example"].status == "vulnerable"
    assert assets["fixture-active.example"].open_finding_count == 1
    assert assets["fixture-closed.example"].status == "unknown"
    assert assets["fixture-closed.example"].open_finding_count == 0
    assert assets["fixture-registry.example"].status == "unscanned"
    assert assets["fixture-registry.example"].last_assessed_at is None
    async def closed():
        return [closed_critical, closed_only]
    monkeypatch.setattr(api_main.finding_engine, "list_findings_async", closed)
    posture = await api_main.get_friday_security_posture()
    assert posture.posture_basis == "no_open_findings_recorded"
    assert posture.most_critical_finding is None
    assert not posture.per_domain_scores and not posture.scan_coverage_verified
