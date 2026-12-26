"""UTP-076 probe: cache provenance + token budget identity.

Run from Inference/:  python3 ../docs/collaboration/UTP-076-PROBE.py
Cache-level checks (gateway-level checks are in
Inference/tests/test_utp076_cache_provenance.py with a provider stub).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Inference"))

from app.inference_runtime.response_cache import (
    CachePolicy,
    ContextClass,
    SafeResponseCache,
    TemplateSpec,
)

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")


cache = SafeResponseCache(CachePolicy())
cache.register_template(TemplateSpec(
    template_id="t", invariant_slots=frozenset({"request_id"})))
fp = SafeResponseCache.context_fingerprint({}, None)
payload = {"model": "model-a", "max_tokens": 37}
cache.store(namespace="ns", payload=payload,
            value={"text": "A", "provider": "p", "model": "model-a"},
            context_class=ContextClass.PUBLIC, context_fingerprint=fp,
            template_id="t",
            template_slots={"symbol": "X", "request_id": "1"})

same = cache.lookup(namespace="ns", payload=payload,
                    context_class=ContextClass.PUBLIC,
                    context_fingerprint=fp, template_id="t",
                    template_slots={"symbol": "X", "request_id": "2"})
check("true hit retains original provenance",
      same.hit and same.value["provider"] == "p"
      and same.value["model"] == "model-a")

for label, changed in [("different model", {"model": "model-b", "max_tokens": 37}),
                       ("different budget", {"model": "model-a", "max_tokens": 99})]:
    hit = cache.lookup(namespace="ns", payload=changed,
                       context_class=ContextClass.PUBLIC,
                       context_fingerprint=fp, template_id="t",
                       template_slots={"symbol": "X", "request_id": "2"})
    check(f"{label} cannot reuse template output", not hit.hit)

print(f"UTP-076 PROBE {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
