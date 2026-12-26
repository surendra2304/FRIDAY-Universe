"""UTP-072 probe: test results bound to exact artifact + result log.

Run from Forge/. Exercises the real pytest runner and every defect
from paired verdict 6503152682 on PR #4767.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from app.verification.artifact_binding import bind_test_result, review_artifact
except ImportError:
    bind_test_result = None
check("artifact binding API exists", bind_test_result is not None)

if bind_test_result:
    tmp = Path(tempfile.mkdtemp(prefix="utp072_"))
    artifact = tmp / "program.py"
    artifact.write_text("def add(a,b):\n    return a+b\n")
    test = tmp / "test_program.py"
    test.write_text("from program import add\n"
                    "def test_add():\n    assert add(2,3)==5\n")
    run = subprocess.run([sys.executable, "-m", "pytest", "-q",
                          "-p", "no:cacheprovider", str(test)],
                         capture_output=True, text=True, cwd=tmp)
    log = tmp / "result.log"
    log.write_text(run.stdout + run.stderr)
    receipt = bind_test_result(artifact=artifact, result_path=str(log),
                               exit_code=run.returncode)
    print(receipt)
    review = review_artifact(artifact=artifact, receipt=receipt)
    check("exact artifact + exact result log verified, exit agrees",
          review["verified"] is True and receipt["exit_code"] == 0
          and run.returncode == 0 and bool(receipt["result_digest"]))

    original_log = log.read_text()
    log.write_text("FAIL completely different result\n")
    check("replaced result log flagged not tested",
          review_artifact(artifact=artifact,
                          receipt=receipt)["status"] == "not_tested")
    log.unlink()
    check("deleted result log flagged not tested",
          review_artifact(artifact=artifact,
                          receipt=receipt)["status"] == "not_tested")
    log.write_text(original_log)

    try:
        bind_test_result(artifact=artifact, result_path=str(artifact),
                         exit_code=0)
        check("result log cannot be the artifact itself", False)
    except ValueError:
        check("result log cannot be the artifact itself", True)

    garbage = tmp / "garbage.log"
    garbage.write_text("garbage, no outcome here\n")
    try:
        bind_test_result(artifact=artifact, result_path=str(garbage),
                         exit_code=0)
        check("asserted exit 0 with garbage log rejected", False)
    except ValueError:
        check("asserted exit 0 with garbage log rejected", True)

    artifact.write_text("def add(a,b):\n    return a+b+1\n")  # replacement
    check("replaced artifact flagged not tested",
          review_artifact(artifact=artifact,
                          receipt=receipt)["status"] == "not_tested")

    fail_log = tmp / "fail.log"
    fail_log.write_text("1 failed in 0.01s\n")
    failing = bind_test_result(artifact=artifact,
                               result_path=str(fail_log), exit_code=1)
    check("failing tests not marked passed",
          review_artifact(artifact=artifact,
                          receipt=failing)["status"] == "tests_failed")

    if os.geteuid() != 0:
        artifact.chmod(0)
        try:
            bind_test_result(artifact=artifact, result_path=str(log),
                             exit_code=0)
            check("unreadable artifact raises typed ValueError", False)
        except ValueError:
            check("unreadable artifact raises typed ValueError", True)
        except PermissionError:
            check("unreadable artifact raises typed ValueError", False,
                  "raw PermissionError")
        finally:
            artifact.chmod(0o644)
    else:
        check("unreadable artifact raises typed ValueError (root: skipped "
              "in probe, covered in CI test)", True)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
