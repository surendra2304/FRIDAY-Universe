"""UTP-268 probe: context fit. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.providers.context_fit import select_model
except ImportError:
    select_model = None

check("context fit API exists", select_model is not None)
if select_model:
    small = {"model_id": "fixture-small", "context_limit": 1000,
             "healthy": True}
    large = {"model_id": "fixture-large", "context_limit": 8000,
             "healthy": True}
    selected = select_model([small, large], request_tokens=4000)
    capacity = select_model([small, {**large, "healthy": False}],
                            request_tokens=4000)
    no_fit = select_model([small, large], request_tokens=20000)
    print(selected)
    print(capacity, no_fit)
    check("fitting model selected", selected["model_id"] == "fixture-large")
    check("capacity unavailable distinct",
          capacity["status"] == "capacity_unavailable"
          and capacity["model_id"] is None)
    check("no-fit typed, no truncation", no_fit["status"] == "no_fit"
          and no_fit["truncated"] is False)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
