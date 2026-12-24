"""UTP-072: test results bind to the exact delivered artifact."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.artifact_binding import digest_of, record_run, review


def _receipt(exit_code=0):
    return record_run(artifact_path="out/program.py", content=b"print('a')\n",
                      test_paths=["tests/test_program.py"], exit_code=exit_code)


def test_exact_artifact_verified_with_paths_and_exit_code():
    result = review(receipt=_receipt(), delivered_path="out/program.py",
                    delivered=b"print('a')\n")
    assert result["status"] == "verified" and result["verified"] is True
    assert result["test_paths"] == ["tests/test_program.py"]
    assert result["exit_code"] == 0
    assert result["delivered_digest"] == digest_of(b"print('a')\n")


def test_replacement_flagged_not_tested():
    result = review(receipt=_receipt(), delivered_path="out/program.py",
                    delivered=b"print('b')\n")
    assert result["status"] == "not_tested" and result["verified"] is False
    assert result["delivered_digest"] != result["receipt_digest"]


def test_same_filename_does_not_verify():
    result = review(receipt=_receipt(), delivered_path="out/program.py",
                    delivered=b"")
    assert result["verified"] is False


def test_failing_tests_not_marked_passed():
    result = review(receipt=_receipt(exit_code=1),
                    delivered_path="out/program.py", delivered=b"print('a')\n")
    assert result["status"] == "tests_failed" and result["verified"] is False
    assert result["exit_code"] == 1


def test_no_executed_tests_not_verified():
    receipt = record_run(artifact_path="out/program.py",
                         content=b"print('a')\n", test_paths=[], exit_code=0)
    result = review(receipt=receipt, delivered_path="out/program.py",
                    delivered=b"print('a')\n")
    assert result["status"] == "not_tested" and result["verified"] is False
