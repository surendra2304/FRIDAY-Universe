import pytest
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


def test_m16_output_dir_and_hostile_request_typed(tmp_path):
    for bad in (None, 123, [], b"/tmp"):
        try:
            BoundedTaskRoute(bad)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass

    class Hostile(dict):
        def items(self):
            raise RuntimeError("SECRET-VALUE")

    route = BoundedTaskRoute(str(tmp_path))
    result = route.submit(Hostile(request_id="r1", text="hi"))
    assert result["status"] == "rejected"
    assert route.executions == 0


def test_m16_replay_after_artifact_deletion_not_completed(tmp_path):
    route = BoundedTaskRoute(str(tmp_path))
    result = route.submit({"request_id": "req-1", "text": "hello"})
    assert result["status"] == "completed"
    os.unlink(os.path.join(str(tmp_path), result["artifact"]))
    replay = route.submit({"request_id": "req-1", "text": "hello"})
    assert replay["status"] == "rejected"
    assert replay["error_type"] == "artifact_missing"


def test_m16_symlink_escape_and_duplicate(tmp_path):
    route = BoundedTaskRoute(str(tmp_path))
    assert route.submit({"request_id": " req-1 ", "text": "hello"})["status"] == "completed"
    assert route.submit({"request_id": "req-1", "text": "other"})["status"] == "rejected"
    victim = tmp_path / "victim.txt"
    victim.write_text("safe")
    (tmp_path / "req-9.txt").symlink_to(victim)
    assert route.submit({"request_id": "req-9", "text": "PWNED"})["status"] == "rejected"
    assert victim.read_text() == "safe"


def test_m16_hostile_str_subclass_and_nul_typed(tmp_path):
    class Hostile(str):
        def strip(self, *args):
            raise ValueError("SECRET-VALUE")

    route = BoundedTaskRoute(str(tmp_path))
    for bad in ({"request_id": Hostile("r1"), "text": "hi"},
                {"request_id": "r1", "text": Hostile("hi")},
                {"request_id": "r1", "text": "a\x00b"}):
        result = route.submit(bad)
        assert result["status"] == "rejected"
    assert route.executions == 0
    try:
        route.executions = 10**400
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_executions_readonly_and_artifact_terminal(tmp_path):
    route = BoundedTaskRoute(str(tmp_path))
    with pytest.raises(ValueError):
        route.executions = 999999
    (tmp_path / "r1.txt").write_text("old")
    first = route.submit({"request_id": "r1", "text": "new"})
    assert first["error_type"] == "artifact_exists" and first["terminal"] is True
    assert route.submit({"request_id": "r1", "text": "new"}) == first


def test_m16_malformed_never_executes(tmp_path):
    route = BoundedTaskRoute(str(tmp_path))
    result = route.submit({"request_id": "", "text": "hi"})
    assert result["status"] == "rejected"
    assert route.executions == 0
