"""UTP-043: generated expected values vs an independent reference."""
import subprocess
import sys

from app.verification.golden_values import (
    extract_golden_pairs,
    GoldenPair, verify_against_reference,
)

REFERENCE = {"add(2, 3)": 5, "add(10, 20)": 30, "mul(6, 7)": 42}
REVISION = "utp043-reference-v1"


def _project(tmp_path, impl="def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n"):
    (tmp_path / "calc.py").write_text(impl)
    (tmp_path / "test_calc_generated.py").write_text(
        "from calc import add, mul\n\n"
        "def test_backed():\n    assert add(2, 3) == 5\n    assert mul(6, 7) == 42\n\n"
        "def test_unsupported():\n    assert add(10, 20) == 31\n")
    return tmp_path


def test_unsupported_flagged_backed_accepted(tmp_path):
    pairs, _ = extract_golden_pairs(_project(tmp_path))
    report = verify_against_reference(pairs, REFERENCE, reference_revision=REVISION)
    by_call = {o["call"]: o for o in report["outcomes"]}
    assert by_call["add(2, 3)"]["status"] == "accepted"
    assert by_call["mul(6, 7)"]["status"] == "accepted"
    assert by_call["add(10, 20)"]["status"] == "flagged"
    assert by_call["add(10, 20)"]["reference_value"] == 30
    assert report["reference_revision"] == REVISION
    assert report["reference_available"] is True


def test_no_reference_is_unresolved_not_impl_ground_truth(tmp_path):
    pairs, _ = extract_golden_pairs(_project(tmp_path))
    report = verify_against_reference(pairs, {}, reference_revision=None)
    assert report["status"] == "unresolved"
    assert report["reference_available"] is False


def test_mutated_impl_still_fails_and_expectations_unchanged(tmp_path):
    _project(tmp_path, impl="def add(a, b):\n    return a + b + 1\n\ndef mul(a, b):\n    return a * b\n")
    test_file = tmp_path / "test_calc_generated.py"
    before = test_file.read_text()
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         str(test_file), "-k", "test_backed"],
        capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode != 0
    assert test_file.read_text() == before
    pairs, _ = extract_golden_pairs(tmp_path)
    report = verify_against_reference(pairs, REFERENCE, reference_revision=REVISION)
    by_call = {o["call"]: o for o in report["outcomes"]}
    assert by_call["add(2, 3)"]["status"] == "accepted"
    assert by_call["add(10, 20)"]["status"] == "flagged"


def test_m16_strict_reference_types_and_empty():
    pair = GoldenPair(file="tests/test_x.py", test_name="test_x",
                      function="f", call_source="f()", expected_source="True",
                      expected=True, seg_lineno=1, seg_col=0,
                      seg_end_lineno=1, seg_end_col=4)
    out = verify_against_reference([pair], {"f()": 1},
                                   reference_revision="rev1")
    assert out["status"] == "flagged"
    assert verify_against_reference([], {"f()": 1},
                                    reference_revision="rev1")["status"] == "unresolved"
    assert verify_against_reference([pair], {"f()": True},
                                    reference_revision=" ")["status"] == "unresolved"


def test_m16_blank_call_unresolved():
    pair = GoldenPair(file="t.py", test_name="test_x", function="f",
                      call_source="", expected_source="5", expected=5,
                      seg_lineno=1, seg_col=0, seg_end_lineno=1, seg_end_col=4)
    out = verify_against_reference([pair], {"": 5}, reference_revision="rev1")
    assert out["status"] == "unresolved"


def test_m16_unsupported_never_accepted(tmp_path):
    pairs, _ = extract_golden_pairs(_project(tmp_path))
    report = verify_against_reference(pairs, REFERENCE, reference_revision=REVISION)
    flagged = [o for o in report["outcomes"] if o["status"] == "flagged"]
    assert [o["call"] for o in flagged] == ["add(10, 20)"]
    assert report["status"] != "accepted"
