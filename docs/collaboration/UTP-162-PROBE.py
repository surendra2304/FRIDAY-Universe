"""UTP-162 probe: shared request. Run from Inference/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from app.shared_request import SharedRequest, SharedRequestPool
except ImportError:
    SharedRequest = SharedRequestPool = None
check("shared request API exists", SharedRequestPool is not None)
if SharedRequestPool:
    calls = []
    pool = SharedRequestPool(lambda: calls.append(1) or "answer")
    a = pool.new_attempt("k"); a.join("A"); a.join("B"); a.cancel("A")
    out = pool.finish("k")
    check("one invocation only B", len(calls) == 1
          and out["delivered_to"] == ["B"] and pool.cached("k") == "answer")
    b = pool.new_attempt("k2"); b.join("A"); b.cancel("A")
    out2 = pool.finish("k2")
    check("cancelled no cache", out2["status"] == "cancelled"
          and pool.cached("k2") is None)
    c = pool.new_attempt("k"); c.join("A")
    check("retry completes", pool.finish("k")["status"] == "completed")
    # Cancel during provider execution discards the late result.
    pool2 = SharedRequestPool(lambda: att.cancel("A") or "late")
    att = pool2.new_attempt("k"); att.join("A")
    out3 = pool2.finish("k")
    check("late result discarded", out3["status"] == "cancelled"
          and pool2.cached("k") is None)
    # Zero callers: provider never invoked, nothing cached.
    calls3 = []
    pool3 = SharedRequestPool(lambda: calls3.append(1) or "x")
    pool3.new_attempt("k")
    check("zero caller no invoke", pool3.finish("k")["status"] == "no_callers"
          and not calls3 and pool3.cached("k") is None)
    # Non-member cancel is typed and does not echo or remove anyone.
    r = SharedRequest(lambda: "ans"); r.join("a")
    out4 = r.cancel("mallory")
    check("non-member cancel typed", out4["status"] == "not_member"
          and out4["cancelled_caller"] is None and out4["remaining"] == ["a"])
    # delivered_to frozen after completion.
    r.join("b"); r.complete(); r.cancel("a")
    check("delivered_to frozen", r.complete()["delivered_to"] == ["a", "b"])
    # Key bound to attempt; mismatch caches nothing.
    pool4 = SharedRequestPool(lambda: "new")
    att4 = pool4.new_attempt("real"); att4.join("B")
    check("key mismatch refused", pool4.finish("old")["status"] == "key_mismatch"
          and pool4.cached("old") is None
          and pool4.finish("real")["status"] == "completed")
    # finish before any attempt is typed, not raw AttributeError.
    check("finish before attempt typed",
          SharedRequestPool(lambda: 1).finish("k")["status"] == "no_attempt")
    # Surrogate identity refused whole; benign token-1 works.
    r2 = SharedRequest(lambda: 1)
    check("surrogate refused", r2.join("\ud800")["status"] == "invalid_caller"
          and r2.join("token-1")["status"] == "joined")
    # Mutable result is not aliased into the cache.
    pool5 = SharedRequestPool(lambda: {"v": [1]})
    att5 = pool5.new_attempt("k"); att5.join("A")
    pool5.finish("k")["result"]["v"].append(2)
    check("result not aliased", pool5.cached("k") == {"v": [1]})
    # Provider exception is typed with no exception text.
    def boom():
        raise RuntimeError("secret-provider-text")
    pool6 = SharedRequestPool(boom)
    att6 = pool6.new_attempt("k"); att6.join("A")
    out6 = pool6.finish("k")
    check("provider error typed", out6["status"] == "provider_error"
          and "secret" not in repr(out6) and pool6.cached("k") is None)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
