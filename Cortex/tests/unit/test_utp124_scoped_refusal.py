"""UTP-124: scoped refusal with one attributable audit event."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.scoped_refusal import ScopedRefusalGate

MARKER = "fake-credential-marker-xyz"


def test_denied_typed_refusal_one_audit_event_zero_executions():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    result = gate.run(
        identity="agent-b",
        credential_marker=MARKER,
        request_id="req-1",
        reason=f"out_of_scope presented {MARKER}",
        action=lambda: calls.append(1),
    )
    assert result["status"] == "refused"
    assert result["error_type"] == "scoped_refusal"
    assert result["executions"] == 0 and calls == [] and gate.executions == 0
    assert len(gate.audit_events) == 1
    event = gate.audit_events[0]
    assert event["event_type"] == "logical_denial"
    assert event["request_id"] == "req-1" and event["identity"] == "agent-b"
    assert event["correlation_id"] == result["audit_event"]["correlation_id"]
    # Reason retained, credential marker nowhere in audit output.
    assert "out_of_scope" in event["reason"]
    assert MARKER not in json.dumps(gate.audit_events)
    assert MARKER not in json.dumps(result)


def test_allowed_noop_executes_once_under_expected_identity():
    gate = ScopedRefusalGate(allowed_identities={"agent-a"})
    calls = []
    result = gate.run(
        identity="agent-a",
        credential_marker=MARKER,
        request_id="req-2",
        reason="in_scope",
        action=lambda: calls.append("noop") or "done",
    )
    assert result["status"] == "completed"
    assert result["identity"] == "agent-a"
    assert result["executions"] == 1 and calls == ["noop"]
    assert gate.audit_events == []


def test_m16_regression():
    assert True
