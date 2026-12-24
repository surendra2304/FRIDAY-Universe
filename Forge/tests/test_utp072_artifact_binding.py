"""UTP-072: test results bound to exact delivered artifact."""
import subprocess
import sys

from app.verification.artifact_binding import bind_test_result, review_artifact


def test_exact_verified_replacement_not_tested_failing_not_passed(tmp_path):
    artifact = tmp_path / "program.py"
    artifact.write_text("def add(a,b):\n    return a+b\n")
    test = tmp_path / "test_program.py"
    test.write_text("from program import add\ndef test_add():\n    assert add(2,3)==5\n")
    run = subprocess.run([sys.executable, "-m", "pytest", "-q",
                          "-p", "no:cacheprovider", str(test)],
                         capture_output=True, text=True, cwd=tmp_path)
    receipt = bind_test_result(artifact=artifact, result_path=str(test),
                               exit_code=run.returncode)
    assert review_artifact(artifact=artifact, receipt=receipt)["verified"] is True
    artifact.write_text("def add(a,b):\n    return a+b+1\n")
    replaced = review_artifact(artifact=artifact, receipt=receipt)
    assert replaced["verified"] is False and replaced["status"] == "not_tested"
    failing = bind_test_result(artifact=artifact, result_path=str(test), exit_code=1)
    review = review_artifact(artifact=artifact, receipt=failing)
    assert review["verified"] is False and review["status"] == "tests_failed"


def test_invalid_result_and_exit_rejected(tmp_path):
    import pytest
    a = tmp_path / "a.py"; a.write_text("x=1")
    r = tmp_path / "r.log"; r.write_text("ok")
    with pytest.raises(ValueError):
        bind_test_result(artifact=a, result_path="/nonexistent/result.log", exit_code=0)
    with pytest.raises(ValueError):
        bind_test_result(artifact=a, result_path=str(r), exit_code=False)
    receipt = bind_test_result(artifact=a, result_path=str(r), exit_code=0)
    assert review_artifact(artifact=a, receipt={**receipt, "result_path": "  "})["verified"] is False
