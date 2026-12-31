"""UTP-072: test results bound to exact delivered artifact + result log."""
import os
import subprocess
import sys

import pytest

from app.verification.artifact_binding import bind_test_result, review_artifact


def _pair(tmp_path, log="1 passed in 0.01s\n"):
    artifact = tmp_path / "program.py"
    artifact.write_text("def add(a,b):\n    return a+b\n")
    result = tmp_path / "result.log"
    result.write_text(log)
    return artifact, result


def test_exact_verified_replacement_not_tested_failing_not_passed(tmp_path):
    artifact = tmp_path / "program.py"
    artifact.write_text("def add(a,b):\n    return a+b\n")
    test = tmp_path / "test_program.py"
    test.write_text("from program import add\ndef test_add():\n    assert add(2,3)==5\n")
    run = subprocess.run([sys.executable, "-m", "pytest", "-q",
                          "-p", "no:cacheprovider", str(test)],
                         capture_output=True, text=True, cwd=tmp_path)
    log = tmp_path / "result.log"
    log.write_text(run.stdout + run.stderr)
    receipt = bind_test_result(artifact=artifact, result_path=str(log),
                               exit_code=run.returncode)
    assert receipt["result_digest"]
    assert review_artifact(artifact=artifact, receipt=receipt)["verified"] is True
    artifact.write_text("def add(a,b):\n    return a+b+1\n")
    replaced = review_artifact(artifact=artifact, receipt=receipt)
    assert replaced["verified"] is False and replaced["status"] == "not_tested"
    fail_log = tmp_path / "fail.log"
    fail_log.write_text("1 failed in 0.01s\n")
    failing = bind_test_result(artifact=artifact, result_path=str(fail_log),
                               exit_code=1)
    review = review_artifact(artifact=artifact, receipt=failing)
    assert review["verified"] is False and review["status"] == "tests_failed"


def test_result_replacement_or_deletion_not_tested(tmp_path):
    artifact, result = _pair(tmp_path, log="PASS\n")
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    assert review_artifact(artifact=artifact, receipt=receipt)["verified"] is True
    result.write_text("FAIL completely different result\n")
    review = review_artifact(artifact=artifact, receipt=receipt)
    assert review["verified"] is False and review["status"] == "not_tested"
    result.write_text("PASS\n")  # same bytes again verifies
    assert review_artifact(artifact=artifact, receipt=receipt)["verified"] is True
    result.unlink()
    review = review_artifact(artifact=artifact, receipt=receipt)
    assert review["verified"] is False and review["status"] == "not_tested"


def test_result_must_not_be_the_artifact_itself(tmp_path):
    artifact, result = _pair(tmp_path)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact, result_path=str(artifact),
                         exit_code=0)
    link = tmp_path / "alias.log"
    link.symlink_to(artifact)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact, result_path=str(link), exit_code=0)
    hard = tmp_path / "hard.log"
    os.link(artifact, hard)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact, result_path=str(hard), exit_code=0)
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    forged = {**receipt, "result_path": str(artifact)}
    assert review_artifact(artifact=artifact, receipt=forged)["status"] == "not_tested"


def test_exit_code_must_agree_with_result_log(tmp_path):
    artifact, _ = _pair(tmp_path)
    cases = [
        ("garbage, no outcome here\n", 0),
        ("FAIL\n", 0),
        ("1 passed, 1 failed\n", 0),
        ("PASS\n", 1),
        ("1 passed in 0.01s\n", 1),
        ("", 0),
        ("   \n", 0),
    ]
    for index, (log, code) in enumerate(cases):
        result = tmp_path / f"r{index}.log"
        result.write_text(log)
        with pytest.raises(ValueError):
            bind_test_result(artifact=artifact, result_path=str(result),
                             exit_code=code)
    ok = tmp_path / "ok.log"
    ok.write_text("2 passed, 0 failed\n")
    receipt = bind_test_result(artifact=artifact, result_path=str(ok),
                               exit_code=0)
    assert review_artifact(artifact=artifact, receipt=receipt)["verified"] is True


def test_invalid_result_and_exit_rejected(tmp_path):
    artifact, result = _pair(tmp_path)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact,
                         result_path="/nonexistent/result.log", exit_code=0)
    for bad_exit in (False, True, 0.0, "0", None, 256, -256, 10 ** 400):
        with pytest.raises(ValueError):
            bind_test_result(artifact=artifact, result_path=str(result),
                             exit_code=bad_exit)
    for bad_result in (None, 123, "", "  ", str(tmp_path)):
        with pytest.raises(ValueError):
            bind_test_result(artifact=artifact, result_path=bad_result,
                             exit_code=0)
    for bad_artifact in (None, 123, "", "/nonexistent/a.py", tmp_path):
        with pytest.raises(ValueError):
            bind_test_result(artifact=bad_artifact,
                             result_path=str(result), exit_code=0)
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    assert review_artifact(artifact=artifact,
                           receipt={**receipt, "result_path": "  "})["verified"] is False


def test_unreadable_files_typed_not_raw(tmp_path):
    if os.geteuid() == 0:
        pytest.skip("root bypasses file permissions")
    artifact, result = _pair(tmp_path)
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    artifact.chmod(0)
    try:
        with pytest.raises(ValueError):
            bind_test_result(artifact=artifact, result_path=str(result),
                             exit_code=0)
        assert review_artifact(artifact=artifact,
                               receipt=receipt)["status"] == "not_tested"
    finally:
        artifact.chmod(0o644)
    result.chmod(0)
    try:
        with pytest.raises(ValueError):
            bind_test_result(artifact=artifact, result_path=str(result),
                             exit_code=0)
        assert review_artifact(artifact=artifact,
                               receipt=receipt)["status"] == "not_tested"
    finally:
        result.chmod(0o644)


def test_tampered_or_legacy_receipt_not_tested(tmp_path):
    artifact, result = _pair(tmp_path)
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    legacy = {k: v for k, v in receipt.items()
              if k not in ("result_digest", "result_size", "artifact_size")}
    tampered = [
        legacy,
        {**receipt, "extra": 1},
        {**receipt, "result_digest": "0" * 64},
        {**receipt, "artifact_digest": "not-a-digest"},
        {**receipt, "exit_code": False},
        {**receipt, "exit_code": 1},
        {**receipt, "artifact_size": True},
        "not-a-dict",
        None,
    ]
    for bad in tampered:
        review = review_artifact(artifact=artifact, receipt=bad)
        assert review["verified"] is False
        assert review["status"] == "not_tested"


def test_path_semantics_copy_not_tested_symlink_alias_verified(tmp_path):
    artifact, result = _pair(tmp_path)
    receipt = bind_test_result(artifact=artifact, result_path=str(result),
                               exit_code=0)
    copy = tmp_path / "copy.py"
    copy.write_bytes(artifact.read_bytes())
    assert review_artifact(artifact=copy,
                           receipt=receipt)["status"] == "not_tested"
    alias = tmp_path / "alias.py"
    alias.symlink_to(artifact)
    assert review_artifact(artifact=alias, receipt=receipt)["verified"] is True
    padded = bind_test_result(artifact=artifact,
                              result_path=f"  {result}  ", exit_code=0)
    assert review_artifact(artifact=artifact, receipt=padded)["verified"] is True


def test_fifo_and_surrogate_path_rejected(tmp_path):
    artifact, result = _pair(tmp_path)
    fifo = tmp_path / "pipe.log"
    os.mkfifo(fifo)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact, result_path=str(fifo), exit_code=0)
    with pytest.raises(ValueError):
        bind_test_result(artifact=artifact,
                         result_path=str(result) + "\ud800", exit_code=0)
    empty = tmp_path / "empty.py"
    empty.write_bytes(b"")
    with pytest.raises(ValueError):
        bind_test_result(artifact=empty, result_path=str(result), exit_code=0)


def test_muse11_credential_path_refused(tmp_path):
    artifact, result = _pair(tmp_path, log="PASS\n")
    for bad in ("akia123", "aiza123", "sk-ab1"):
        bad_path = tmp_path / bad
        bad_path.write_text("x")
        with pytest.raises(ValueError):
            bind_test_result(artifact=bad_path, result_path=str(result), exit_code=0)
