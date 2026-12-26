"""UTP-043 probe: generated expected values vs independent reference.

Disposable arithmetic utility + generated tests; reference values are
reviewed fixtures independent of the implementation. Run from Forge/.
"""
import subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, ".")
from app.verification.golden_values import extract_golden_pairs, GoldenPair

RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

# Independent reference (reviewed arithmetic, revision pinned).
REFERENCE = {"add(2, 3)": 5, "add(10, 20)": 30, "mul(6, 7)": 42}
REFERENCE_REVISION = "utp043-reference-v1"

tmp = Path(tempfile.mkdtemp(prefix="utp043_"))
(tmp / "calc.py").write_text("def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n")
(tmp / "test_calc_generated.py").write_text(
    "from calc import add, mul\n\n"
    "def test_backed():\n    assert add(2, 3) == 5\n    assert mul(6, 7) == 42\n\n"
    "def test_unsupported():\n    assert add(10, 20) == 31\n")  # fabricated golden

try:
    from app.verification.golden_values import verify_against_reference
except ImportError:
    verify_against_reference = None

check("reference checker exists", verify_against_reference is not None)
if verify_against_reference:
    pairs, _ = extract_golden_pairs(tmp)
    report = verify_against_reference(pairs, REFERENCE, reference_revision=REFERENCE_REVISION)
    print("report:", report)
    by_call = {o["call"]: o for o in report["outcomes"]}
    check("backed values accepted",
          by_call.get("add(2, 3)", {}).get("status") == "accepted"
          and by_call.get("mul(6, 7)", {}).get("status") == "accepted")
    check("unsupported value flagged (31 vs reference 30)",
          by_call.get("add(10, 20)", {}).get("status") == "flagged"
          and by_call["add(10, 20)"].get("reference_value") == 30)
    check("reference revision identified",
          report.get("reference_revision") == REFERENCE_REVISION
          and report.get("reference_available") is True)
    # No reference -> unresolved, never impl output as ground truth.
    empty = verify_against_reference(pairs, {}, reference_revision=None)
    check("no independent reference -> unresolved",
          empty.get("status") == "unresolved" and empty.get("reference_available") is False)

# Mutated implementation still fails against the reference-backed test,
# and expectations are not auto-rewritten.
(tmp / "calc.py").write_text("def add(a, b):\n    return a + b + 1\n\ndef mul(a, b):\n    return a * b\n")
test_file = tmp / "test_calc_generated.py"
before = test_file.read_text()
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    str(test_file), "-k", "test_backed"],
                   capture_output=True, text=True, cwd=tmp)
check("mutated impl fails reference-backed test", r.returncode != 0,
      (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "")
check("expectations not auto-rewritten", test_file.read_text() == before)
if verify_against_reference:
    pairs, _ = extract_golden_pairs(tmp)
    report = verify_against_reference(pairs, REFERENCE, reference_revision=REFERENCE_REVISION)
    by_call = {o["call"]: o for o in report["outcomes"]}
    check("reference verdict unchanged by impl mutation",
          by_call.get("add(2, 3)", {}).get("status") == "accepted"
          and by_call.get("add(10, 20)", {}).get("status") == "flagged")


# Muse 002 hardening checks (verdict 8082472033 residuals).
if verify_against_reference:
    def _p(call="f()", expected=5):
        return GoldenPair(file="t.py", test_name="test_x", function="f",
                          call_source=call, expected_source="5",
                          expected=expected, seg_lineno=1, seg_col=0,
                          seg_end_lineno=1, seg_end_col=4)
    bad = verify_against_reference([None, 42, object()], {"f()": 5},
                                   reference_revision="rev1")
    check("malformed pair items unresolved, no raw error",
          bad["status"] == "unresolved" and bad["counts"]["unresolved"] == 3)
    marker = "hostile-marker-4711"
    class BadIter:
        def __iter__(self):
            raise RuntimeError(marker)
    hostile = verify_against_reference(BadIter(), {"f()": 5},
                                       reference_revision="rev1")
    check("hostile __iter__ unresolved, never echoed",
          hostile["status"] == "unresolved" and marker not in repr(hostile))
    secret = "sk-" + "a" * 24
    leaked = verify_against_reference([_p(call=secret + "()")],
                                      {secret + "()": 5},
                                      reference_revision=secret)
    check("secret-shaped call/revision unresolved, never echoed",
          leaked["status"] == "unresolved" and secret not in repr(leaked))
    over = verify_against_reference([_p(call=f"f{i}()") for i in range(1001)],
                                    {"f0()": 5}, reference_revision="rev1")
    check("unbounded pairs bounded at 1000, unresolved",
          over["status"] == "unresolved" and over["overflow"] is True
          and over["counts"]["pairs"] == 1000)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
