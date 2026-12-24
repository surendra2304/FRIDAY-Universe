import os
import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

for p in [
    "packages/core/src",
    "packages/event_schema/src",
    "packages/agents/src",
    "packages/ai_universe_adapter/src",
    "packages/workflow_engine/src",
    "apps/api/src",
]:
    sys.path.insert(0, os.path.abspath(p))

from cortex_ai_universe_adapter import AIMode, RequestClassification, RequestClassifier
from cortex_workflow_engine import WorkflowState, WorkflowStateMachine


@pytest.mark.asyncio
async def test_conversion_drop_diagnosis_without_evidence_fails_closed():
    """
    Diagnosis planning without an authenticated result cannot claim resolution.
    """
    mock_db = AsyncMock()
    mock_db.add = MagicMock()
    mock_db.commit = AsyncMock(return_value=None)
    mock_db.execute = AsyncMock(return_value=None)
    sm = WorkflowStateMachine(db=mock_db)
    classifier = RequestClassifier()

    # 1. Classify trigger as STRATEGIC -> DEBATE mode
    event_type = "conversion.drop_anomaly"
    classification, mode = classifier.classify(event_type, {})
    assert classification == RequestClassification.STRATEGIC
    assert mode == AIMode.DEBATE

    # 2. Start Diagnosis Workflow
    ctx = await sm.start_workflow(
        workflow_name="CONVERSION_DROP_DIAGNOSIS",
        trigger_event={"type": event_type, "drop_pct": 34.5, "step": "checkout"},
        context_data={"funnel_id": "main_checkout_funnel"},
    )

    # 3. Execute multi-agent diagnosis workflow
    completed_ctx = await sm.execute_conversion_drop_diagnosis(ctx, ai_client=None)

    assert completed_ctx.current_state == WorkflowState.FAILED
    step_names = [s["step"] for s in completed_ctx.steps]
    assert "DIAGNOSE_DROP" in step_names
    assert "FORM_HYPOTHESIS" not in step_names
    assert "VERIFY_TOP_HYPOTHESIS" not in step_names
    assert "RESOLVE_INCIDENT" not in step_names
    assert completed_ctx.steps[-1]["result"]["resolution_verified"] is False
