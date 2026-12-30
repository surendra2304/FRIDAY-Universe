"""UTP-030: approval recovery without duplicating notification or action.

Disposable queue file, mock notification sink, counted no-op executor.
No real notification, external message, or high-risk operation.
"""
import pytest

import sentinel.gatekeeper.approval_dispatcher as dispatcher_module
from sentinel.gatekeeper.approval_dispatcher import ApprovalDispatcher


@pytest.fixture()
def sink(monkeypatch, tmp_path):
    state = {"up": False, "sent": 0}

    def mock_send(self, text):
        if not state["up"]:
            return False
        state["sent"] += 1
        return True

    monkeypatch.setattr(ApprovalDispatcher, "_send_telegram", mock_send)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "utp030-fake-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "utp030-fake-chat")
    monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
    monkeypatch.delenv("SENTINEL_DISCORD_WEBHOOK_URL", raising=False)
    monkeypatch.setenv("SENTINEL_PENDING_APPROVALS_PATH", str(tmp_path / "queue.json"))
    monkeypatch.setenv("SENTINEL_ENV_FILE", str(tmp_path / "nope.env"))
    dispatcher_module._FILE_ENV_CACHE = None
    saved = ApprovalDispatcher._instance
    yield state
    ApprovalDispatcher._instance = saved
    dispatcher_module._FILE_ENV_CACHE = None


def _fresh():
    ApprovalDispatcher._instance = None
    return ApprovalDispatcher()


def test_outage_restart_recovers_exactly_one_notification(sink):
    d1 = _fresh()
    p = d1.submit_approval("UTP030", "guarded_noop", {}, risk_level="HIGH", timeout_sec=3600)
    assert sink["sent"] == 0
    assert p.notified is False

    sink["up"] = True
    d2 = _fresh()  # restart; first use restores and recovers the prompt
    assert any(x["request_id"] == p.request_id for x in d2.get_pending_list())
    assert sink["sent"] == 1

    d3 = _fresh()  # second restart must not duplicate
    d3.get_pending_list()
    assert sink["sent"] == 1


def test_decision_is_final_under_receipt_replay(sink):
    sink["up"] = True
    executed = []
    d = _fresh()
    p = d.submit_approval("UTP030", "guarded_noop", {}, risk_level="HIGH", timeout_sec=3600)
    assert sink["sent"] == 1

    decided = d.decide(p.token, approve=True, reason="utp030")
    assert decided.status.value == "APPROVED"
    executed.append(p.request_id)

    replay = d.decide(p.token, approve=True, reason="replay")
    assert replay.decided_at == decided.decided_at
    flip = d.decide(p.token, approve=False, reason="flip")
    assert flip.status.value == "APPROVED"
    assert flip.decided_at == decided.decided_at

    d2 = _fresh()  # restart: single decision persists, no re-notify
    again = d2.decide(p.token, approve=False)
    assert again.status.value == "APPROVED"
    assert again.decided_at == decided.decided_at
    assert sink["sent"] == 1
    assert executed == [p.request_id]


def test_expired_and_unknown_are_non_executable(sink):
    sink["up"] = True
    d = _fresh()
    p = d.submit_approval("UTP030", "guarded_noop", {}, risk_level="HIGH", timeout_sec=3600)
    p.expires_at -= 7200  # fake-clock advance beyond expiry
    d._persist_pending()
    expired = d.decide(p.token, approve=True)
    assert expired.status.value == "EXPIRED"
    # Replay cannot resurrect an expired approval.
    assert d.decide(p.token, approve=True).status.value == "EXPIRED"
    assert d.decide("utp030-unknown-token", approve=True) is None


def test_approve_string_rejected(sink):
    sink["up"] = True
    d = _fresh()
    p = d.submit_approval("UTP030", "guarded_noop", {}, risk_level="HIGH", timeout_sec=3600)
    with pytest.raises(ValueError):
        d.decide(p.token, approve="false")
