"""UTP-044 probe: adaptive routing inside verified catalogue. Run from Inference/."""
import sys
sys.path.insert(0, ".")
from app.inference_runtime.contracts import Capability, CompletionRequest, Message, ProviderEndpoint
from app.inference_runtime.health import ProviderHealth
from app.inference_runtime.adaptive_router import AdaptiveRouter

RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))

CAPS=frozenset({Capability.CHAT})
FAST=ProviderEndpoint("stub-fast","fast-v1",CAPS,base_latency_seconds=0.1)
QUALITY=ProviderEndpoint("stub-quality","quality-v1",CAPS,base_latency_seconds=1.0)
FAST2=ProviderEndpoint("stub-fast2","fast-v2",CAPS,base_latency_seconds=0.2)
ROGUE=ProviderEndpoint("rogue","unverified-v9",CAPS,base_latency_seconds=0.01)
ENDPOINTS=[FAST,QUALITY,FAST2,ROGUE]

try:
    from app.inference_runtime.adaptive_router import VerifiedCatalogue, DegradedNoEligibleModel
except ImportError:
    VerifiedCatalogue=None

check("verified catalogue API exists", VerifiedCatalogue is not None)
if VerifiedCatalogue:
    catalogue=VerifiedCatalogue(version="utp044-catalogue-v1",
        tiers={"fast":{(FAST.provider,FAST.model),(FAST2.provider,FAST2.model)},
               "quality":{(QUALITY.provider,QUALITY.model)}})
    check("advertised models are catalogue only",
          set(catalogue.advertised_models())=={"fast-v1","fast-v2","quality-v1"})
    health=ProviderHealth(); router=AdaptiveRouter(health)
    simple=CompletionRequest(model="auto",messages=(Message("user","hi"),))
    complex_=CompletionRequest(model="auto",messages=(Message("user","prove theorem"),))
    invocations=[]
    def serve(req,complexity):
        d=router.route_catalogued(req,ENDPOINTS,catalogue,complexity=complexity)
        invocations.append((d.endpoint.provider,d.endpoint.model))
        return d
    d1=serve(simple,"simple"); d2=serve(simple,"simple"); d3=serve(complex_,"complex")
    check("simple -> fast tier", d1.tier=="fast" and d1.endpoint.model in {"fast-v1","fast-v2"}, str(d1))
    check("repetitions agree", (d1.endpoint.provider,d1.endpoint.model)==(d2.endpoint.provider,d2.endpoint.model))
    check("complex -> quality tier", d3.tier=="quality" and d3.endpoint.model=="quality-v1")
    check("rogue never invoked", all(m!="unverified-v9" for _,m in invocations))
    check("receipt matches invocation + catalogue version",
          d1.catalogue_version=="utp044-catalogue-v1" and invocations[0]==(d1.endpoint.provider,d1.endpoint.model))
    # Preferred fast provider unavailable -> eligible fallback w/ typed reason
    for _ in range(3): health.failure(d1.endpoint.provider,"down")
    d4=serve(simple,"simple")
    check("fallback advertised approved + typed reason",
          d4.endpoint.model in {"fast-v1","fast-v2","quality-v1"} and d4.endpoint.provider!=d1.endpoint.provider
          and d4.fallback_reason=="preferred_unavailable", str(d4))
    # No eligible model -> degraded 503, no fabricated identity
    for p in ["stub-fast","stub-fast2","stub-quality"]:
        for _ in range(3): health.failure(p,"down")
    try:
        serve(simple,"simple"); raised=None
    except DegradedNoEligibleModel as e:
        raised=e
    check("no eligible -> degraded 503 no fabricated model",
          raised is not None and raised.status_code==503 and raised.model is None,
          str(raised))
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
