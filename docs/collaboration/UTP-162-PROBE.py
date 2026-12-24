"""UTP-162 probe: shared request. Run from Inference/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from app.shared_request import SharedRequestPool
except ImportError:
    SharedRequestPool = None
check("shared request API exists", SharedRequestPool is not None)
if SharedRequestPool:
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    a = pool.new_attempt(); a.join("A"); a.join("B"); a.cancel("A")
    out = pool.finish("k"); print(out)
    check("one invocation only B", len(calls) == 1
          and out["delivered_to"] == ["B"])
    b = pool.new_attempt(); b.join("A"); b.cancel("A")
    out2 = pool.finish("k2"); print(out2)
    check("cancelled no cache", out2["status"] == "cancelled"
          and pool.cached("k2") is None)
    c = pool.new_attempt(); c.join("A")
    check("retry completes", pool.finish("k")["status"] == "completed")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
