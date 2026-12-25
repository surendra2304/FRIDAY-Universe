"""FRIDAY consumes partial Memora receipts without a duplicate local write."""
import json
from unittest.mock import Mock

import pytest

from friday.memory.memora_client import MemoraClient


@pytest.mark.parametrize(
    "http_status,receipt_status,expected,local_write,capture,bad_wire,capture_error",
    [
        (201, "success", "success", 0, 1, False, False),
        (207, "partial_failure", "partial_failure", 0, 1, False, False),
        (207, "partial_failure", "partial_failure", 0, 1, False, True),
        (207, "partial_security_rejection", "partial_security_rejection", 0, 0, False, False),
        (207, "future_unknown_partial", "remote_partial_unverified", 0, 0, False, False),
        (207, None, "remote_partial_unverified", 0, 0, True, False),
        (None, None, "local_only", 1, 1, False, False),
    ],
)
def test_partial_interaction_receipts(
    monkeypatch, http_status, receipt_status, expected, local_write, capture, bad_wire, capture_error
):
    # No client initialization, provider call, disk state, or actual HTTP.
    client = object.__new__(MemoraClient)
    client.remote_enabled = True
    client.base_url = "https://memora.invalid"
    client.write_timeout = 1.0
    monkeypatch.setattr(client, "sanitize_for_persistence", lambda value: value)
    monkeypatch.setattr(client, "_remote_headers", lambda *args, **kwargs: {})
    capture_turn = Mock(side_effect=RuntimeError('synthetic capture failure') if capture_error else None)
    local_record = Mock(return_value={"status": "success"})
    monkeypatch.setattr(client, "_capture_turn", capture_turn)
    monkeypatch.setattr(client, "_record_locally", local_record)

    body = {"status": receipt_status, "recorded_count": 1, "storage_durable": False}
    class Response:
        status = http_status
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return b'invalid-json' if bad_wire else json.dumps(body).encode()

    def urlopen(*args, **kwargs):
        if http_status is None:
            raise OSError("synthetic transport failure")
        return Response()

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    result = client.record_interaction("friday", "synthetic request", "synthetic answer")
    assert result["status"] == expected
    assert local_record.call_count == local_write
    assert capture_turn.call_count == capture
    if expected in ("partial_failure", "partial_security_rejection"):
        assert result == body
        assert result["storage_durable"] is False
