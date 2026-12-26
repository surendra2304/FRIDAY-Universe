"""UTP-018 probe: long-context routing. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from app.providers.long_context_routing import (
        FakeProvider,
        route_long_request,
    )
except ImportError:
    route_long_request = None

check("long-context routing API exists", route_long_request is not None)
if route_long_request:
    small = FakeProvider("fixture-small", 4_000)
    large = FakeProvider("fixture-large", 32_000)
    text = "fixture " * 9_000
    receipt = route_long_request(text, input_tokens=9_000,
                                 providers=[small, large])
    print(receipt)
    check("small-context provider never called for oversized request",
          small.calls == [] and len(large.calls) == 1
          and large.calls[0]["text"] == text)
    check("receipt identifies actual model, input count, finish status",
          receipt["model_id"] == "fixture-large"
          and receipt["input_count"] == 9_000
          and receipt["finish_status"] == "completed"
          and receipt["truncated"] is False)
    limited = FakeProvider("fixture-large", 32_000, rate_limited=True)
    fallback = route_long_request(text, input_tokens=9_000,
                                  providers=[small, limited])
    check("missing fallback is typed failure, no truncation success",
          fallback["status"] == "missing_fallback"
          and fallback["truncated"] is False and small.calls == [])

    surrogate = FakeProvider("bad-\ud800-model", 32_000)
    bad = route_long_request("fixture", input_tokens=10,
                             providers=[surrogate])
    check("surrogate model identity never completes or echoes",
          bad["status"] == "invalid_request"
          and bad["model_id"] is None and surrogate.calls == [])
    gen_small = FakeProvider("fixture-small", 4_000)
    gen_large = FakeProvider("fixture-large", 32_000)
    gen = route_long_request(text, input_tokens=9_000,
                             providers=(p for p in [gen_small, gen_large]))
    check("generator providers counted correctly",
          gen["provider_calls"] == {"fixture-small": 0,
                                    "fixture-large": 1})
    none_receipt = route_long_request("fixture", input_tokens=10,
                                      providers=None)
    check("providers=None is typed, never raw",
          none_receipt["status"] == "invalid_request")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
