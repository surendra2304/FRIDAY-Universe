"""UTP-228 probe: typed intent deadline outcome. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.providers.intent_deadline import classify_intent
except ImportError:
    classify_intent = None

check("intent deadline API exists", classify_intent is not None)
if classify_intent:
    base = dict(request_id="fixture-req-1",
                provider_id="fixture-provider",
                model_id="fixture-model", deadline_ms=500.0)
    result = {"intent": "check_status", "confidence": 0.97}
    before = classify_intent(**base, result=result, elapsed_ms=499.0)
    after = classify_intent(**base, result=result, elapsed_ms=501.0)
    ambiguous = classify_intent(
        **base, result={**result, "ambiguous": True}, elapsed_ms=100.0)
    outage = classify_intent(
        **base, result=result, elapsed_ms=100.0, provider_available=False)
    print(before)
    print(after)
    check("just before deadline completes", before["outcome"] == "completion"
          and before["dispatch"] is True)
    check("just after deadline typed timeout, no dispatch",
          after["outcome"] == "timeout" and after["dispatch"] is False
          and after["intent"] is None)
    check("ambiguous clarifies, no dispatch",
          ambiguous["outcome"] == "clarification"
          and ambiguous["dispatch"] is False)
    check("outage typed timeout with provider evidence",
          outage["outcome"] == "timeout"
          and outage["provider_id"] == "fixture-provider"
          and outage["model_id"] == "fixture-model")

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
