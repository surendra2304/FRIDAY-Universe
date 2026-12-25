"""FRIDAY accepts only scoped interaction receipts; never replay a remote attempt."""
import json
import urllib.error
from unittest.mock import Mock

import pytest
from friday.memory.memora_client import MemoraClient


def _receipt(status="success", *, durable=True, episodic=True, skipped=None, rejected=None):
    return {
        "status": status, "agent": "friday", "owner_agent": "friday", "scope": "PRIVATE",
        "recorded_count": 1, "memory_ids": ["fixture-id"],
        "receipts": [{"id": "fixture-id", "owner_agent": "friday", "scope": "PRIVATE",
                      "storage_backend": "oracle" if durable else "sqlite"}],
        "episodic_recorded": episodic, "skipped": skipped or [], "security_rejections": rejected or [],
        "storage_backend": "oracle" if durable else "sqlite", "storage_durable": durable,
        "storage_durability": "shared_durable" if durable else "process_local",
    }


@pytest.mark.parametrize("code,body,expected,capture", [
    (201, _receipt(), "success", 1),
    (200, _receipt(durable=False), "success", 1),
    (207, _receipt("partial_failure", episodic=True, skipped=[{"reason": "fixture_error"}]), "partial_failure", 1),
    (207, _receipt("partial_failure", episodic=False, skipped=[{"reason": "fixture_error"}]), "partial_failure", 0),
    (207, _receipt("partial_failure", skipped=[{"reason": "policy_denied"}]), "partial_failure", 0),
    (207, _receipt("partial_security_rejection", rejected=[{"reason": "SecurityPolicyViolation"}]), "partial_security_rejection", 0),
    (207, {"status": "partial_failure"}, "remote_partial_unverified", 0),
    (207, _receipt("future_unknown"), "remote_partial_unverified", 0),
    (207, b"invalid-json", "remote_partial_unverified", 0),
    (201, b"invalid-json", "remote_receipt_unverified", 0),
    (201, _receipt("future_unknown"), "remote_receipt_unverified", 0),
    (201, _receipt(episodic=False), "remote_receipt_unverified", 0),
    (201, {**_receipt(), "storage_durable": "true"}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "storage_durability": "process_local"}, "remote_receipt_unverified", 0),
    (201, {**_receipt(durable=False), "storage_durable": True}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "owner_agent": "foreign"}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "scope": "SHARED"}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "recorded_count": True}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "memory_ids": ["different"]}, "remote_receipt_unverified", 0),
    (201, {**_receipt(), "receipts": [{"id": "fixture-id", "owner_agent": "foreign", "scope": "PRIVATE", "storage_backend": "fixture"}]}, "remote_receipt_unverified", 0),
    (207, _receipt("partial_failure"), "remote_partial_unverified", 0),
    (401, {}, "remote_rejected", 0), (403, {}, "remote_rejected", 0),
    (400, {}, "remote_rejected", 0), (422, {}, "remote_rejected", 0),
    (500, {}, "remote_receipt_unverified", 0), (429, {}, "remote_receipt_unverified", 0),
    (None, {}, "remote_receipt_unverified", 0),
])
def test_interaction_receipt_fail_closed(monkeypatch, code, body, expected, capture):
    client = object.__new__(MemoraClient)
    client.remote_enabled = True
    client.base_url = "https://memora.invalid"
    client.write_timeout = 1.0
    monkeypatch.setattr(client, "sanitize_for_persistence", lambda value: value)
    monkeypatch.setattr(client, "_remote_headers", lambda *args, **kwargs: {})
    local = Mock(return_value={"status": "success"})
    observed = Mock()
    monkeypatch.setattr(client, "_record_locally", local)
    monkeypatch.setattr(client, "_capture_turn", observed)

    class Response:
        status = code
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return body if isinstance(body, bytes) else json.dumps(body).encode()

    def fake(*args, **kwargs):
        if code is None:
            raise OSError("synthetic ambiguous transport failure")
        if code >= 400:
            raise urllib.error.HTTPError("https://memora.invalid", code, "fixture", {}, None)
        return Response()

    send = Mock(side_effect=fake)
    monkeypatch.setattr("urllib.request.urlopen", send)
    result = client.record_interaction("friday", "fixture request", "fixture answer")
    assert result["status"] == expected
    assert send.call_count == 1
    assert local.call_count == 0
    assert observed.call_count == capture
    if expected in ("success", "partial_failure", "partial_security_rejection"):
        assert result == body
        assert result["storage_durable"] is body["storage_durable"]


@pytest.mark.parametrize("status", ["success", "partial_failure"])
def test_accepted_receipt_capture_exception_never_replays(monkeypatch, status):
    client = object.__new__(MemoraClient)
    client.remote_enabled, client.write_timeout = True, 1.0
    client.base_url = "https://memora.invalid"
    monkeypatch.setattr(client, "sanitize_for_persistence", lambda value: value)
    monkeypatch.setattr(client, "_remote_headers", lambda *args, **kwargs: {})
    capture = Mock(side_effect=RuntimeError("synthetic capture failure"))
    local = Mock()
    monkeypatch.setattr(client, "_capture_turn", capture)
    monkeypatch.setattr(client, "_record_locally", local)
    body = _receipt(status, skipped=[{"reason": "fixture_error"}] if status == "partial_failure" else None)
    class Response:
        status = 207 if body["status"] == "partial_failure" else 201
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return json.dumps(body).encode()
    send = Mock(return_value=Response())
    monkeypatch.setattr("urllib.request.urlopen", send)
    assert client.record_interaction("friday", "fixture", "answer") == body
    assert send.call_count == capture.call_count == 1
    local.assert_not_called()


@pytest.mark.parametrize("remote_enabled", [False, True])
def test_local_fallback_only_before_dispatch(monkeypatch, remote_enabled):
    client = object.__new__(MemoraClient)
    client.remote_enabled = remote_enabled
    client.base_url = "https://memora.invalid"
    client.write_timeout = 1.0
    monkeypatch.setattr(client, "sanitize_for_persistence", lambda value: value)
    monkeypatch.setattr(client, "_remote_headers", Mock(side_effect=ValueError("fixture request prep")))
    local = Mock(return_value={"status": "success"})
    capture = Mock()
    send = Mock()
    monkeypatch.setattr(client, "_record_locally", local)
    monkeypatch.setattr(client, "_capture_turn", capture)
    monkeypatch.setattr("urllib.request.urlopen", send)
    assert client.record_interaction("friday", "fixture", "answer") == {"status": "local_only", "cloud": False}
    local.assert_called_once()
    capture.assert_not_called()
    send.assert_not_called()
