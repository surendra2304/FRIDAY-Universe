"""UTP-259 probe: provider readiness. Run from Inference/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.providers.provider_readiness import aggregate_readiness
except ImportError:
    aggregate_readiness = None

check("provider readiness API exists", aggregate_readiness is not None)
if aggregate_readiness:
    marker = "fixture-sentinel-marker"
    pools = [
        {"pool_id": "dummy-pool-a", "configured": 3, "eligible": 2,
         "internal_note": marker},
        {"pool_id": "dummy-pool-b", "configured": 2, "eligible": 0,
         "internal_note": marker},
        None,
    ]
    view = aggregate_readiness(pools)
    print(view)
    check("names/counts match fixture",
          view["total_configured"] == 5 and view["total_eligible"] == 2)
    check("marker omitted", marker not in str(view)
          and view["credential_material_included"] is False)
    check("absent metadata unknown not zero",
          view["pools"][2]["status"] == "unknown"
          and view["pools"][2]["configured"] is None
          and view["unknown_pools"] == 1)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
