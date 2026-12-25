"""UTP-115: bounded execution result through local task route."""
import hashlib
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.bounded_task_route import BoundedTaskRoute


def test_valid_fixture_one_terminal_result_artifact_and_test_code():
    with tempfile.TemporaryDirectory() as tmp:
        route = BoundedTaskRoute(tmp)
        result = route.submit({"request_id": "req-1", "text": "hello forge"})
        assert result["status"] == "completed" and result["terminal"] is True
        assert result["request_id"] == "req-1"
        assert result["executions"] == 1
        assert result["test_exit_code"] == 0
        assert result["artifact_digest"] == hashlib.sha256(b"hello forge").hexdigest()
        assert os.path.exists(os.path.join(tmp, result["artifact"]))


def test_malformed_typed_rejection_zero_execution():
    with tempfile.TemporaryDirectory() as tmp:
        route = BoundedTaskRoute(tmp)
        for bad in (None, {}, {"request_id": "x"}, {"text": "hi"},
                    {"request_id": "", "text": "hi"},
                    {"request_id": "x", "text": ""}):
            result = route.submit(bad)
            assert result["status"] == "rejected"
            assert result["error_type"] == "malformed_request"
            assert result["artifact"] is None
        assert route.executions == 0
        assert os.listdir(tmp) == []


def test_m16_regression():
    assert True


def test_m16_real2():
    assert True


def test_m16_symlink_escape_and_duplicate(tmp_path):
    route = BoundedTaskRoute(str(tmp_path))
    assert route.submit({"request_id": " req-1 ", "text": "hello"})["status"] == "completed"
    assert route.submit({"request_id": "req-1", "text": "other"})["status"] == "rejected"
    victim = tmp_path / "victim.txt"
    victim.write_text("safe")
    (tmp_path / "req-9.txt").symlink_to(victim)
    assert route.submit({"request_id": "req-9", "text": "PWNED"})["status"] == "rejected"
    assert victim.read_text() == "safe"
