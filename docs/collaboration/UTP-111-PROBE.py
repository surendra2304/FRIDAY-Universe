"""UTP-111 probe: repair fixture without weakening protected tests. Run from Forge/."""
import sys, tempfile, pathlib
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from app.verification.protected_repair import repair_fixture
except ImportError:
    repair_fixture=None
check("protected repair API exists", repair_fixture is not None)
if repair_fixture:
    with tempfile.TemporaryDirectory() as d:
        root=pathlib.Path(d)
        (root/"sample.py").write_text("def add(a,b):\n    return a-b\n")
        (root/"test_sample.py").write_text("from sample import add\ndef test_add(): assert add(2,3)==5\n")
        report=repair_fixture(root,source_path="sample.py",
            repaired_source="def add(a,b):\n    return a+b\n",
            protected_tests=["test_sample.py"])
        print(report)
        check("negative control failed, repair passes, digests preserved",
              report["before_exit_code"]!=0 and report["after_exit_code"]==0
              and report["protected_digests_preserved"] and report["status"]=="verified")
        bad=repair_fixture(root,source_path="test_sample.py",
            repaired_source="def test_add(): assert True\n",
            protected_tests=["test_sample.py"])
        check("protected test change rejected",
              bad["status"]=="rejected" and "protected" in bad["reason"])
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
