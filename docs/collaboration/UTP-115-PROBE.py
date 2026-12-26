"""UTP-115 probe: bounded task route. Run from Forge/."""
import sys, tempfile
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from forge.bounded_task_route import BoundedTaskRoute
except ImportError:
    BoundedTaskRoute = None
check("bounded task route API exists", BoundedTaskRoute is not None)
if BoundedTaskRoute:
    with tempfile.TemporaryDirectory() as tmp:
        route = BoundedTaskRoute(tmp)
        ok = route.submit({"request_id": "req-1", "text": "hello forge"})
        bad = route.submit({"request_id": "req-2"})
        print(ok); print(bad)
        check("valid one terminal result artifact+test code",
              ok["status"] == "completed" and ok["terminal"] is True
              and ok["test_exit_code"] == 0 and bool(ok["artifact_digest"]))
        check("malformed typed rejection no execution",
              bad["status"] == "rejected"
              and bad["error_type"] == "malformed_request"
              and route.executions == 1)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
