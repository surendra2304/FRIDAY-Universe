"""UTP-257 synthetic auth-state gate fixtures; no account or credentials."""
from friday.core.auth_task_gate import run_gated_task


def test_signed_out_and_unavailable_are_distinct_and_never_run_action():
    calls = []
    completed = {}
    action = lambda: calls.append("ran") or {"ok": True}

    signed_out = run_gated_task("signed_out", action_id="fixture-1", action=action, completed=completed)
    unavailable = run_gated_task("unavailable", action_id="fixture-1", action=action, completed=completed)

    assert signed_out.status == "sign_in_required"
    assert unavailable.status == "service_unavailable"
    assert signed_out.credentials_requested is False
    assert unavailable.credentials_requested is False
    assert calls == []
    assert completed == {}


def test_only_explicit_authorization_runs_and_replay_does_not_duplicate():
    calls = []
    completed = {}
    action = lambda: calls.append("ran") or {"fixture": "result-1"}

    first = run_gated_task("authorized", action_id="fixture-1", action=action, completed=completed)
    replay = run_gated_task("authorized", action_id="fixture-1", action=action, completed=completed)

    assert first.status == "completed"
    assert first.action_ran is True
    assert replay.status == "already_completed"
    assert replay.result == first.result
    assert replay.action_ran is False
    assert calls == ["ran"]


def test_unknown_and_action_failure_do_not_create_success_receipts():
    calls = []
    completed = {}
    action = lambda: calls.append("ran")

    unknown = run_gated_task("maybe", action_id="fixture-1", action=action, completed=completed)
    assert unknown.status == "auth_state_unknown"
    assert calls == []

    def fail():
        calls.append("ran")
        raise RuntimeError("fixture failure")

    failed = run_gated_task("authorized", action_id="fixture-2", action=fail, completed=completed)
    assert failed.status == "task_failed"
    assert failed.action_ran is True
    assert "fixture-2" not in completed
