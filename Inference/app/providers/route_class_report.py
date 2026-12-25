"""UTP-129: route outcomes and deadlines separately by request class.

Counts and rates use observed distinct receipts only (deduped by
request_id; replays do not inflate denominators). Deadline and hop
contributions trace to matching requests. Missing class or mandatory
hop evidence marks the report incomplete — never a normal zero.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import math
from typing import Any, Iterable, Mapping


def route_class_report(
    receipts: Iterable[Mapping[str, Any]],
    *,
    mandatory_hops: Iterable[str] = (),
) -> dict[str, Any]:
    mandatory = set(mandatory_hops)
    seen: dict[str, Mapping[str, Any]] = {}
    incomplete_reasons: list[str] = []
    for receipt in receipts or []:
        request_id = receipt.get("request_id")
        if not request_id:
            incomplete_reasons.append("missing_request_id")
            continue
        if request_id in seen:
            continue  # replay: distinct receipts only
        seen[request_id] = receipt

    classes: dict[str, dict[str, Any]] = {}
    by_class: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for receipt in seen.values():
        request_class = receipt.get("request_class")
        if not request_class:
            incomplete_reasons.append(
                f"missing_class:{receipt.get('request_id')}")
            continue
        by_class[request_class].append(receipt)

    for request_class, rows in sorted(by_class.items()):
        denominator = len(rows)
        fallback = sum(1 for r in rows if r.get("fallback") is True)
        timeouts = sum(1 for r in rows if r.get("timeout") is True)
        hop_totals: Counter[str] = Counter()
        hop_requests: dict[str, list[str]] = defaultdict(list)
        class_incomplete = []
        for row in rows:
            hops = row.get("hops")
            if hops is None:
                class_incomplete.append(f"missing_hops:{row['request_id']}")
                continue
            present = {h.get("name") for h in hops}
            missing = mandatory - present
            if missing:
                class_incomplete.append(
                    f"missing_hop:{row['request_id']}:{','.join(sorted(missing))}")
            for hop in hops:
                if not isinstance(hop, Mapping) or not isinstance(hop.get("name"), str):
                    class_incomplete.append("malformed_hop"); continue
                elapsed = hop.get("elapsed_ms", 0)
                if isinstance(elapsed,bool) or not isinstance(elapsed,(int,float)):
                    class_incomplete.append("invalid_elapsed"); continue
                try: elapsed=float(elapsed)
                except OverflowError:
                    class_incomplete.append("invalid_elapsed"); continue
                if not math.isfinite(elapsed) or elapsed < 0:
                    class_incomplete.append("invalid_elapsed"); continue
                hop_totals[hop["name"]] += elapsed
                hop_requests[hop["name"]].append(row["request_id"])
        classes[request_class] = {
            "denominator": denominator,
            "selected_routes": dict(Counter(r.get("selected_route") for r in rows)),
            "served_routes": dict(Counter(r.get("served_route") for r in rows)),
            "fallback_count": fallback,
            "fallback_rate": fallback / denominator if denominator else None,
            "timeout_count": timeouts,
            "timeout_rate": timeouts / denominator if denominator else None,
            "hop_elapsed_ms": dict(hop_totals),
            "hop_request_ids": {k: sorted(v) for k, v in hop_requests.items()},
            "status": "incomplete" if class_incomplete else "complete",
            "incomplete_reasons": class_incomplete,
        }
        incomplete_reasons.extend(class_incomplete)

    return {
        "status": "incomplete" if incomplete_reasons else "complete",
        "distinct_receipts": len(seen),
        "classes": classes,
        "incomplete_reasons": incomplete_reasons,
    }
