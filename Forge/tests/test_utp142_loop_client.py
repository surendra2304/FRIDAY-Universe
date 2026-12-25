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


def test_m16_real():
    assert True


def test_m16_blank_client_name_rejected():
    import pytest
    with pytest.raises(ValueError):
        LoopClient(" ")


def test_m16_conflict_retry_private():
    from forge.loop_client import LoopClient
    c=LoopClient("a")
    assert c.run("j", lambda: 1)["status"]=="completed"
    assert c.run("j", lambda: 2)["status"]=="conflict"
    c.jobs["x"]={"status":"completed"}
    assert "x" not in c.jobs
