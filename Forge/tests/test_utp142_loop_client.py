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


def test_m16_deepcopy_base_exception_typed_recorded_once():
    class Hostile:
        def __deepcopy__(self, memo):
            raise KeyboardInterrupt("secret-text")
    c = LoopClient("a")
    calls = []
    result = c.run("j", lambda: calls.append(1) or Hostile())
    assert result["status"] == "failed"
    assert result["error"] == "result_copy_failed"
    assert result["executions"] == 1
    assert "secret-text" not in str(result)
    assert c.jobs["j"]["executions"] == 1


def test_m16_forged_private_state_ignored_no_reopen():
    c = LoopClient("a")
    c._jobs = {"j": {"status": "completed", "job_id": "j",
                     "client": "a", "value": "forged", "executions": 0}}
    result = c.run("j", lambda: "real")
    assert result["status"] == "completed" and result["value"] == "real"
    c.close()
    c._closed = False
    assert c.closed is True
    assert c.run("k", lambda: 1)["status"] == "unavailable"


def test_m16_cumulative_executions_on_failed_retry():
    c = LoopClient("a")
    def boom():
        raise RuntimeError("nope")
    assert c.run("j", boom)["executions"] == 1
    second = c.run("j", boom)
    assert second["status"] == "failed" and second["executions"] == 2
    assert c.run("j", lambda: "ok")["executions"] == 3


def test_m16_control_char_job_id_and_name_rejected():
    c = LoopClient("a")
    for bad in ["j\x00x", "j\nx", "j\x7fx"]:
        result = c.run(bad, lambda: 1)
        assert result["status"] == "failed" and result["job_id"] is None
    try:
        LoopClient("a\x00b")
    except ValueError:
        pass
    else:
        raise AssertionError("control-char name accepted")


def test_m16_error_label_bounded():
    evil = type("Evil" + "x" * 200, (Exception,), {})
    c = LoopClient("a")
    def boom():
        raise evil("secret")
    result = c.run("j", boom)
    assert result["error"] == "work_failed"
    assert "secret" not in str(result)


def test_m16_secret_shaped_error_class_generic_label():
    secret_cls = type("SECRETTOKEN", (Exception,), {})
    c = LoopClient("a")
    def boom():
        raise secret_cls("x")
    result = c.run("j", boom)
    assert result["error"] == "work_failed"
    assert "SECRETTOKEN" not in str(result)
    def boom2():
        raise RuntimeError("x")
    assert c.run("k", boom2)["error"] == "RuntimeError"


def test_m16_retained_jobs_bounded_eviction():
    from forge.loop_client import MAX_RETAINED_JOBS
    c = LoopClient("a")
    for i in range(MAX_RETAINED_JOBS + 5):
        assert c.run(f"j{i}", lambda: 1)["status"] == "completed"
    assert len(c.jobs) == MAX_RETAINED_JOBS
    assert "j0" not in c.jobs
    assert f"j{MAX_RETAINED_JOBS + 4}" in c.jobs


def test_m16_closed_never_executes():
    client = LoopClient("closed-m16")
    client.close()
    calls = []
    result = client.run("j9", lambda: calls.append(1))
    assert result["status"] == "unavailable" and calls == []


def test_muse3_credential_shadow_rename_result_residual():
    c = LoopClient("a")
    bad = ["secret-1", "token-1", "session-1", "cookie-1", "jwt-1",
           "vault-1", "keystore-1", "mfa-1", "totp-1", "2fa-1",
           "mysession-1", "xsessiony-1", "admin:hunter2",
           "https://user:pass123@host/x", "s3cret-1", "\u0301\u0302"]
    for i, name in enumerate(bad):
        result = c.run(name, lambda: 1)
        assert result["status"] == "failed", name
        assert result["job_id"] is None, name
        assert name not in str(result), name
        assert name not in str(c.jobs), name
    for name in bad:
        try:
            LoopClient(name)
        except ValueError:
            continue
        raise AssertionError(name)
    for good in ("monkey-1", "keyboard-1", "author-1", "secretary-1",
                 "task-1", "risk-1", "tokenizer-1"):
        assert LoopClient(good).run(good, lambda: 1)["status"] == "completed"
    # Case/separator/accent shadows are one job, executed once.
    calls = []
    first = c.run("Job-1", lambda: calls.append(1) or 7)
    for shadow in ("job-1", "job_1", "job.1", "JOB1", "j\u00f3b-1"):
        replay = c.run(shadow, lambda: calls.append(1) or 9)
        assert replay["status"] == "completed" and replay["value"] == 7
    assert len(calls) == 1
    # Rename: receipts carry current name, no stale client.
    c.name = "renamed"
    assert c.jobs[first["job_id"]]["client"] == "renamed"
    assert c.run("job-1", lambda: 9)["client"] == "renamed"
    # Result values screened/bounded, never retained verbatim.
    for i, value in enumerate(["secret-1", {"k": "token-1"},
                               ["x" * 5000], list(range(2000))]):
        result = c.run(f"r{i}", lambda v=value: v)
        assert result["status"] == "failed", i
        assert result["error"] == "result_value_refused", i
        assert "secret-1" not in str(c.jobs)
        assert "token-1" not in str(c.jobs)


def test_tp14_joined_credential_forms_refused():
    c = LoopClient("a")
    bad = ["xotp", "otpabc", "xpin", "pinabc", "xseed", "seedabc",
           "xmfa", "certificate-1", "login-1"]
    for i, name in enumerate(bad):
        result = c.run(name, lambda: 1)
        assert result["status"] == "failed", name
        assert result["job_id"] is None, name
        assert name not in str(result), name
        assert name not in str(c.jobs), name
        try:
            LoopClient(name)
        except ValueError:
            pass
        else:
            raise AssertionError(name)
        # Result values refused/redacted whole, never retained.
        result = c.run(f"r{i}", lambda v=name: v)
        assert result["status"] == "failed", name
        assert result["error"] == "result_value_refused", name
        assert name not in str(c.jobs), name
    for good in ("shipping-1", "opinion-1", "pineapple-1",
                 "seedling-1", "secretary-1", "tokenizer-1",
                 "monkey-1", "keyboard-1", "author-1", "task-1"):
        assert LoopClient(good).run(good, lambda: 1)["status"] == "completed"
