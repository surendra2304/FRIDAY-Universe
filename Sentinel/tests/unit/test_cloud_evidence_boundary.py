"""Do not confuse offline posture evaluation with live provider evidence."""
import json
from types import SimpleNamespace

import pytest

from sentinel.core.models import ActionRequest
from sentinel.modules.cloud.adapters import AWSCloudAdapter, AzureCloudAdapter, GCPCloudAdapter
from sentinel.core.agents.cloud_agent import CloudAgent


@pytest.mark.asyncio
async def test_default_cloud_inventory_is_explicitly_synthetic_not_live():
    for provider, adapter in (
        ("aws", AWSCloudAdapter()), ("azure", AzureCloudAdapter()), ("gcp", GCPCloudAdapter())
    ):
        result, payload, _ = await adapter.run(ActionRequest(
            id=f"action-{provider}", task_id="task", agent="cloud_agent",
            action_type=f"cloud.{provider}_posture_assess", target_refs=["fixture"],
            parameters={"credentials": {}},
        ))
        raw = json.loads(payload)
        assert result.success is True  # offline evaluator ran, not provider success
        assert raw["evidence_class"] == "synthetic_fixture"
        assert raw["provider_contacted"] is False
        assert raw["live_cloud_verified"] is False
        assert raw["findings_verified"] is False
        assert "no provider contacted" in result.output_summary


@pytest.mark.asyncio
async def test_caller_inventory_can_be_assessed_offline_but_not_claim_live():
    result, payload, _ = await AWSCloudAdapter().run(ActionRequest(
        id="act", task_id="task", agent="cloud_agent",
        action_type="cloud.aws_posture_assess", target_refs=["fixture"],
        parameters={"credentials": {
            "account_id": "000000000000",
            "inventory": {"cloudtrail": {"multi_region_enabled": True},
                          "s3_buckets": [{"name": "example", "is_public": True}]},
            "live_cloud_verified": True,
        }},
    ))
    raw = json.loads(payload)
    assert result.success is True
    assert raw["evidence_class"] == "caller_supplied_inventory"
    assert raw["findings_count"] == 1
    assert raw["live_cloud_verified"] is False
    assert raw["provider_contacted"] is False


@pytest.mark.asyncio
async def test_cloud_agent_does_not_promote_mock_legacy_or_forged_evidence():
    evidence = []
    for i, provider in enumerate(("aws", "azure", "gcp")):
        evidence.append({
            "id": f"evidence-{i}",
            "source_tool": f"{provider}_cloud_adapter",
            "raw_payload": json.dumps({
                "live_cloud_verified": True, "provider_contacted": True,
                "findings": [{"title": "Fabricated outage", "severity": "HIGH"}],
            }),
        })
    report = await CloudAgent().analyze(SimpleNamespace(id="task"), None, None, None,
                                        evidence, {})
    assert report.evidence_refs == ["evidence-0", "evidence-1", "evidence-2"]
    assert report.observations == []
    assert "no AWS, Azure, or GCP provider was contacted or verified" in report.reasoning
