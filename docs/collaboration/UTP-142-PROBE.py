"""UTP-142 probe: independent loops. Run from Forge/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.loop_client import LoopClient
except ImportError:
    LoopClient = None
check("loop client API exists", LoopClient is not None)
if LoopClient:
    first, second = LoopClient("first"), LoopClient("second")
    first.close()
    closed = first.run("j", lambda: 1)
    healthy = second.run("j", lambda: "ok")
    print(closed); print(healthy)
    check("closed bounded unavailable", closed["status"] == "unavailable"
          and closed["executions"] == 0)
    check("healthy completes once", healthy["status"] == "completed"
          and healthy["value"] == "ok")
    check("no leak", "error" not in healthy)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
