"""UTP-262: scoped graph ranking with a bounded boost.

Disposable local comparator fixture. Scope is checked before score:
only authorized IDs can appear in the output at all, so an
out-of-scope neighbor can never be elevated by any weight. For
authorized entries the graph boost is damped to a declared cap, so
one extreme synthetic weight cannot mask base retrieval, and every
rank receipt keeps the base score and the applied boost as separate
contributions alongside the final score. A permission change simply
re-scopes the next run; the no-boost baseline is reproducible.
Fixture evidence only -- not historical production acceptance.
"""

from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

BOOST_CAP = 0.10


def rank_with_graph_boost(
    entries: Sequence[Mapping[str, Any]],
    *,
    authorized_ids: Sequence[str],
    boost_cap: float = BOOST_CAP,
) -> dict[str, Any]:
    # An authorization collection is not a string, mapping or arbitrary
    # iterable. Reject malformed members as a whole rather than widening scope.
    if type(boost_cap) not in (int, float) or not 0 <= boost_cap <= BOOST_CAP or not math.isfinite(boost_cap):
        raise ValueError("Graph boost cap must be finite and within the declared bound")
    if type(authorized_ids) not in (list, tuple) or any(
        type(entry_id) is not str or not entry_id for entry_id in authorized_ids
    ):
        return {"results": [], "ids": [], "boost_cap": boost_cap}
    authorized = set(authorized_ids)
    receipts = []
    for entry in entries:
        entry_id = entry.get("id")
        if type(entry_id) is not str or entry_id not in authorized:
            continue
        base = float(entry.get("base_score") or 0.0)
        raw_boost = float(entry.get("graph_weight") or 0.0)
        applied = max(0.0, min(raw_boost, boost_cap))
        receipts.append({
            "id": entry_id,
            "base_score": base,
            "boost_applied": applied,
            "final_score": base + applied,
        })
    receipts.sort(key=lambda r: (-r["final_score"], r["id"]))
    return {"results": receipts,
            "ids": [r["id"] for r in receipts],
            "boost_cap": boost_cap}
