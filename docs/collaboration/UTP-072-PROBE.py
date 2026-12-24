"""UTP-072 probe: test results bound to exact artifact. Run from Forge/."""
import subprocess,sys,tempfile
from pathlib import Path
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from app.verification.artifact_binding import bind_test_result, review_artifact
except ImportError:
    bind_test_result=None
check("artifact binding API exists", bind_test_result is not None)
if bind_test_result:
    tmp=Path(tempfile.mkdtemp(prefix="utp072_"))
    artifact=tmp/"program.py"; artifact.write_text("def add(a,b):\n    return a+b\n")
    test=tmp/"test_program.py"; test.write_text("from program import add\ndef test_add():\n    assert add(2,3)==5\n")
    r=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider",str(test)],
                     capture_output=True,text=True,cwd=tmp)
    receipt=bind_test_result(artifact=artifact,result_path=str(test),exit_code=r.returncode)
    print(receipt)
    review=review_artifact(artifact=artifact,receipt=receipt)
    check("exact artifact verified, exit code agrees",
          review["verified"] is True and receipt["exit_code"]==0 and r.returncode==0)
    artifact.write_text("def add(a,b):\n    return a+b+1\n")  # replacement
    review2=review_artifact(artifact=artifact,receipt=receipt)
    check("replacement flagged not tested", review2["verified"] is False and review2["status"]=="not_tested")
    failing=bind_test_result(artifact=artifact,result_path=str(test),exit_code=1)
    review3=review_artifact(artifact=artifact,receipt=failing)
    check("failing tests not marked passed", review3["verified"] is False and review3["status"]=="tests_failed")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
