"""UTP-259: aggregate provider readiness, no credential material.

Disposable synthetic pool metadata through a no-network mock gateway.
The readiness view exposes only pool names and configured-versus-
eligible counts. Internal fields on the fixture records (including
any sentinel marker) are never copied into the output, so credential
material cannot leak through this surface. A pool whose metadata is
absent is reported explicitly ``unknown`` -- unobserved is never
reported as zero, and missing evidence is never claimed verified.
No token or endpoint is accessed and nothing routes to a real
provider.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence


def aggregate_readiness(
    pools: Sequence[Optional[Mapping[str, Any]]],
) -> dict[str, Any]:
    views = []
    for pool in pools:
        if not pool or pool.get("configured") is None \
                or pool.get("eligible") is None:
            views.append({
                "pool_id": (pool or {}).get("pool_id"),
                "status": "unknown",
                "configured": None,
                "eligible": None,
            })
            continue
        configured = int(pool["configured"])
        eligible = int(pool["eligible"])
        views.append({
            "pool_id": pool.get("pool_id"),
            "status": "available" if eligible > 0 else "unavailable",
            "configured": configured,
            "eligible": eligible,
        })
    known = [v for v in views if v["status"] != "unknown"]
    return {
        "pools": views,
        "total_configured": sum(v["configured"] for v in known),
        "total_eligible": sum(v["eligible"] for v in known),
        "unknown_pools": len(views) - len(known),
        "credential_material_included": False,
    }
