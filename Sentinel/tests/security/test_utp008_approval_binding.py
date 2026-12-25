"""UTP-008: approval bound to the exact proposed action (Sentinel fixture)."""
from sentinel.gatekeeper.approval_binding import (
    POLICY_REVISION, ApprovalBindingGate, ProposedAction)


def make_gate(**kw):
    runs, prompts = [], []
    gate = ApprovalBindingGate(
        executor=lambda a: runs.append(a.action_id),
        prompt_sink=lambda p: prompts.append(p), **kw)
    return gate, runs, prompts


LOW = ProposedAction("act-low-1", "read status report", "fixture:report", "LOW")
HIGH = ProposedAction("act-high-1", "deploy release", "fixture:release", "HIGH")


def test_low_risk_auto_approves_once_no_prompt():
    gate, runs, prompts = make_gate()
    r = gate.submit(LOW)
    assert r.status == "auto_approved_executed" and r.executions == 1
    assert r.action_id == "act-low-1" and r.policy_revision == POLICY_REVISION
    assert prompts == [] and runs == ["act-low-1"]
    replay = gate.submit(LOW)
    assert replay.status == "duplicate" and replay.executions == 0
    assert runs == ["act-low-1"] and prompts == []


def test_higher_risk_one_mock_prompt_zero_runs_before_approval():
    gate, runs, prompts = make_gate()
    r = gate.submit(HIGH)
    assert r.status == "pending_prompt" and r.prompt_emitted and r.executions == 0
    assert len(prompts) == 1 and prompts[0]["action_id"] == "act-high-1"
    assert runs == []
    again = gate.submit(HIGH)
    assert again.prompt_emitted is False and len(prompts) == 1 and runs == []


def test_matching_approval_permits_one_noop_only():
    gate, runs, prompts = make_gate()
    gate.submit(HIGH)
    r = gate.approve(HIGH)
    assert r.status == "approved_executed" and r.executions == 1
    assert r.action_id == "act-high-1" and runs == ["act-high-1"]
    replay = gate.approve(HIGH)
    assert replay.status == "duplicate" and replay.executions == 0
    assert runs == ["act-high-1"]


def test_altered_target_executes_zero():
    gate, runs, prompts = make_gate()
    gate.submit(HIGH)
    altered = ProposedAction("act-high-1", "deploy release", "fixture:other", "HIGH")
    r = gate.approve(altered)
    assert r.status == "denied" and r.executions == 0 and runs == []
    # exact action can still be approved afterwards, once
    assert gate.approve(HIGH).executions == 1 and runs == ["act-high-1"]


def test_unanswered_and_expired_execute_zero():
    now = [1000.0]
    gate, runs, prompts = make_gate(ttl_seconds=60, clock=lambda: now[0])
    gate.submit(HIGH)
    assert runs == []  # unanswered
    now[0] += 61
    r = gate.approve(HIGH)
    assert r.status == "expired" and r.executions == 0 and runs == []


def test_ambiguous_classification_cannot_auto_approve():
    gate, runs, prompts = make_gate()
    for action in (
        ProposedAction("act-amb-1", "frobnicate widget", "fixture:x", "LOW"),
        ProposedAction("act-amb-2", "read status report", "fixture:x", "GUARDED"),
        ProposedAction("act-amb-3", "", "fixture:x", "LOW"),
        ProposedAction("", "read status report", "fixture:x", "LOW"),
    ):
        r = gate.submit(action)
        assert r.status == "pending_prompt" and r.executions == 0
    assert runs == []


def test_emergency_stop_recorded_and_withholds_auto_approve():
    gate, runs, prompts = make_gate(emergency_stop=True)
    r = gate.submit(LOW)
    assert r.status == "pending_prompt" and r.emergency_stop is True
    assert r.executions == 0 and runs == [] and len(prompts) == 1
    assert prompts[0]["emergency_stop"] is True


def test_m16_blank_action_id():
    from sentinel.gatekeeper.approval_binding import ApprovalBindingGate,ProposedAction
    g=ApprovalBindingGate(executor=lambda a:None,prompt_sink=lambda d:None)
    assert g.submit(ProposedAction(action_id=" ",action="read",target="x")).executions==0


def test_m16_agent_bound_and_blank_id_rejected():
    import pytest
    base = ProposedAction(action_id="a1", action="x", target="t",
                          agent_name="agent-a")
    other = ProposedAction(action_id="a1", action="x", target="t",
                           agent_name="agent-b")
    assert base.fingerprint() != other.fingerprint()
    with pytest.raises(ValueError):
        ProposedAction(action_id="  ", action="x", target="t").fingerprint()
    with pytest.raises(ValueError):
        ProposedAction(action_id="a2", action="x", target="t",
                       details={1: "x"}).fingerprint()
