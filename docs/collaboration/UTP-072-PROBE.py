"""UTP-072 probe: artifact binding. Run from Forge/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.artifact_binding import record_run, review
except ImportError:
    record_run = None
check("artifact binding API exists", record_run is not None)
if record_run:
    receipt = record_run(artifact_path="out/program.py",
                         content=b"print('a')\n",
                         test_paths=["tests/test_program.py"], exit_code=0)
    exact = review(receipt=receipt, delivered_path="out/program.py",
                   delivered=b"print('a')\n")
    swapped = review(receipt=receipt, delivered_path="out/program.py",
                     delivered=b"print('b')\n")
    failed = review(receipt=record_run(artifact_path="out/program.py",
                                       content=b"print('a')\n",
                                       test_paths=["tests/test_program.py"],
                                       exit_code=1),
                    delivered_path="out/program.py", delivered=b"print('a')\n")
    print(exact); print(swapped)
    check("exact artifact verified", exact["verified"] is True)
    check("replacement flagged not_tested",
          swapped["status"] == "not_tested" and swapped["verified"] is False)
    check("paths and exit code agree with executed run",
          exact["test_paths"] == ["tests/test_program.py"]
          and exact["exit_code"] == 0)
    check("failing tests not marked passed",
          failed["status"] == "tests_failed" and failed["verified"] is False)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
