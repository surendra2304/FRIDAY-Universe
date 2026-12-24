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

import math
from typing import Any, Mapping, Optional, Sequence


def aggregate_readiness(
    pools: Sequence[Optional[Mapping[str, Any]]],
) -> dict[str, Any]:
    def _count(value: Any) -> Optional[int]:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        try:
            if not math.isfinite(float(value)) or value < 0 \
                    or int(value) != value:
                return None
        except OverflowError:
            return None
        return int(value)

    views = []
    if not isinstance(pools, (list, tuple)):
        pools = [pools]
    for pool in pools:
        pool_id = pool.get("pool_id") if isinstance(pool, Mapping) else None
        pool_id = pool_id.strip() if isinstance(pool_id, str) else None
        configured = _count(pool.get("configured")) \
            if isinstance(pool, Mapping) else None
        eligible = _count(pool.get("eligible")) \
            if isinstance(pool, Mapping) else None
        if not pool_id or configured is None or eligible is None \
                or eligible > configured:
            views.append({
                "pool_id": pool_id or None,
                "status": "unknown",
                "configured": None,
                "eligible": None,
            })
            continue
        views.append({
            "pool_id": pool_id,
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
