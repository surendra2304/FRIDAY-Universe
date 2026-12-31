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


def _pair(call="f()", expected=5, file="t.py", name="test_x"):
    return GoldenPair(file=file, test_name=name, function="f",
                      call_source=call, expected_source="5",
                      expected=expected, seg_lineno=1, seg_col=0,
                      seg_end_lineno=1, seg_end_col=4)


def test_m002_malformed_pair_items_unresolved():
    forged = object.__new__(GoldenPair)  # no fields set
    report = verify_against_reference(
        [None, 42, "f()", {"call_source": "f()"}, object(), forged],
        {"f()": 5}, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["counts"] == {"pairs": 6, "accepted": 0,
                                 "flagged": 0, "unresolved": 6}
    assert all(o["call"] is None and o["expected"] is None
               for o in report["outcomes"])


def test_m002_hostile_iter_and_eq_never_echoed():
    marker = "hostile-marker-4711"

    class BadIter:
        def __iter__(self):
            raise RuntimeError(marker)

    class BadEq:
        def __eq__(self, other):
            raise RuntimeError(marker)

        def __repr__(self):
            return marker

    report = verify_against_reference(
        BadIter(), {"f()": 5}, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["iteration_failed"] is True
    assert marker not in repr(report)
    report = verify_against_reference(
        [_pair(expected=BadEq())], {"f()": BadEq()},
        reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["outcomes"][0]["expected"] is None
    assert report["outcomes"][0]["reference_value"] is None
    assert marker not in repr(report)


def test_m002_secret_and_surrogate_never_echoed():
    secret = "sk-" + "a" * 24
    for pair, reference, revision in [
        (_pair(call=secret + "()"), {secret + "()": 5}, "rev1"),
        (_pair(call="f(\ud800)"), {"f()": 5}, "rev1"),
        (_pair(expected=secret), {"f()": secret}, "rev1"),
        (_pair(), {"f()": 5}, secret),
        (_pair(file=secret), {"f()": 5}, "rev1"),
        (_pair(call="f()\x00"), {"f()": 5}, "rev1"),
    ]:
        report = verify_against_reference(
            [pair], reference, reference_revision=revision)
        assert report["status"] == "unresolved"
        assert secret not in repr(report)
        assert "\ud800" not in repr(report)


def test_m002_unbounded_pairs_bounded():
    report = verify_against_reference(
        [_pair(call=f"f{i}()") for i in range(1001)],
        {"f0()": 5}, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["overflow"] is True
    assert report["counts"]["pairs"] == 1000

    def endless():
        while True:
            yield _pair()

    report = verify_against_reference(
        endless(), {"f()": 5}, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["overflow"] is True
    assert report["counts"]["pairs"] == 1000
    big_reference = {f"f{i}()": i for i in range(1001)}
    report = verify_against_reference(
        [_pair()], big_reference, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["reference_available"] is False


def test_m002_exact_container_values_and_duplicates():
    pair = _pair(expected={"a": [1, True, (2, 3)], "b": {4, 5}})
    reference = {"f()": {"a": [1, True, (2, 3)], "b": {4, 5}}}
    report = verify_against_reference(
        [pair], reference, reference_revision="rev1")
    assert report["status"] == "accepted"
    report = verify_against_reference(
        [_pair(), _pair()], {"f()": 5}, reference_revision="rev1")
    assert report["status"] == "unresolved"
    assert report["counts"]["unresolved"] == 2
    nan_pair = _pair(expected=float("nan"))
    report = verify_against_reference(
        [nan_pair], {"f()": float("nan")}, reference_revision="rev1")
    assert report["status"] == "flagged"


def test_m16_non_ascii_expected_rejected():
    pair = GoldenPair(file="t.py", test_name="test_x", function="f",
                      call_source="f()", expected_source="5", expected="caf\u00e9",
                      seg_lineno=1, seg_col=0, seg_end_lineno=1, seg_end_col=4)
    out = verify_against_reference([pair], {"f()": "caf\u00e9"},
                                   reference_revision="rev1")
    assert out["status"] == "unresolved"


def test_muse11_residual_variants_hostile_shadow():
    def pair(call, exp):
        return GoldenPair(file="t.py", test_name="test_x", function="f",
                          call_source=call, expected_source="x", expected=exp,
                          seg_lineno=1, seg_col=0, seg_end_lineno=1, seg_end_col=1)
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2"):
        out = verify_against_reference([pair("f()", bad)], {"f()": bad},
                                       reference_revision="rev1")
        assert out["status"] == "unresolved"
        assert bad not in repr(out)
    out = verify_against_reference([pair("f()", "secretary-1")],
                                   {"f()": "secretary-1"},
                                   reference_revision="rev1")
    assert out["status"] == "accepted"
    def gen():
        yield pair("f()", 1)
        raise KeyboardInterrupt("caller-text")
    out = verify_against_reference(gen(), {"f()": 1}, reference_revision="rev1")
    assert out["status"] == "unresolved" and "caller-text" not in repr(out)
    out = verify_against_reference([pair("f (1)", 1)], {"f(1)": 1},
                                   reference_revision="rev1")
    assert out["status"] == "accepted"
