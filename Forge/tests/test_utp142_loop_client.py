"""UTP-142: independent loops, bounded close, no leak."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.loop_client import LoopClient


def test_healthy_loop_completes_once():
    client = LoopClient("healthy")
    calls = []
    result = client.run("j1", lambda: calls.append(1) or 42)
    assert result["status"] == "completed" and result["value"] == 42
    again = client.run("j1", lambda: calls.append(1) or 99)
    assert again == result and len(calls) == 1


def test_closed_loop_bounded_unavailable_not_ready():
    client = LoopClient("closed")
    client.close()
    result = client.run("j2", lambda: 1)
    assert result["status"] == "unavailable"
    assert result["reason"] == "loop_closed"
    assert result["executions"] == 0


def test_error_does_not_leak_to_other_loop():
    first, second = LoopClient("first"), LoopClient("second")
    first.close()
    assert first.run("j", lambda: 1)["status"] == "unavailable"
    result = second.run("j", lambda: "ok")
    assert result["status"] == "completed" and result["value"] == "ok"
    assert "error" not in result


def test_m16_invalid_job_id_not_echoed():
    c = LoopClient("a")
    for bad in ["x\ud800", "y" * 513, " ", 7, None]:
        result = c.run(bad, lambda: 1)
        assert result["status"] == "failed"
        assert result["job_id"] is None


def test_m16_blank_client_name_rejected():
    import pytest
    with pytest.raises(ValueError):
        LoopClient(" ")


def test_m16_replay_by_job_id_and_jobs_private():
    c = LoopClient("a")
    assert c.run("j", lambda: 1)["status"] == "completed"
    replay = c.run("j", lambda: 2)
    assert replay["status"] == "completed" and replay["value"] == 1
    c.jobs["x"] = {"status": "completed"}
    assert "x" not in c.jobs


def test_m16_failed_retry_replacement_callable():
    c = LoopClient("a")
    def boom():
        raise RuntimeError("nope")
    assert c.run("j", boom)["status"] == "failed"
    result = c.run("j", lambda: "ok")
    assert result["status"] == "completed" and result["value"] == "ok"


def test_m16_base_exception_propagates_not_swallowed():
    c = LoopClient("a")
    for exc in [KeyboardInterrupt, SystemExit, GeneratorExit]:
        def raise_it(exc=exc):
            raise exc()
        try:
            c.run("j-" + exc.__name__, raise_it)
        except exc:
            continue
        raise AssertionError(exc)


def test_m16_hostile_second_deepcopy_typed_no_secret():
    class Hostile:
        def __init__(self):
            self.copies = 0
        def __deepcopy__(self, memo):
            self.copies += 1
            if self.copies > 1:
                raise RuntimeError("secret-text")
            return Hostile()
    c = LoopClient("a")
    result = c.run("j", lambda: Hostile())
    assert result["status"] == "failed"
    assert result["error"] == "result_copy_failed"
    assert "secret-text" not in str(result)


def test_m16_client_name_mutation_validated():
    c = LoopClient("a")
    for bad in ["x\ud800", "y" * 513, " ", 7]:
        try:
            c.name = bad
        except ValueError:
            continue
        raise AssertionError(bad)
    assert c.name == "a"
    c.name = " b "
    assert c.run("j", lambda: 1)["client"] == "b"
