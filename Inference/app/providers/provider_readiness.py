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
import re, unicodedata, urllib.parse as _up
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
        return int(value) if value <= 1000000 else None

    views = []
    seen_ids = set()
    if type(pools) not in (list, tuple):
        pools = []
    for pool in pools:
        pool_id = pool.get("pool_id") if type(pool) is dict else None
        if type(pool_id) is str:
            try:
                pool_id.encode("utf-8")
            except UnicodeEncodeError:
                pool_id = None
        _skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", pool_id)).casefold()) if type(pool_id) is str else ""
        pool_id = pool_id.strip() if type(pool_id) is str and len(pool_id) <= 512 and not any(k in _skeleton for k in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")) and _skeleton not in ("key","auth","pwd") and any(unicodedata.category(ch).startswith(("L","N")) for ch in pool_id) else None
        configured = _count(pool.get("configured")) if type(pool) is dict else None
        eligible = _count(pool.get("eligible")) if type(pool) is dict else None
        duplicate = pool_id is not None and pool_id in seen_ids
        if pool_id is not None:
            seen_ids.add(pool_id)
        if duplicate or not pool_id or configured is None or eligible is None \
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
