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
    def _clean(value):
        return value.strip() if isinstance(value, str) and value.strip() else None
    if mandatory_hops is None or isinstance(mandatory_hops, (str, bytes, Mapping)):
        mandatory = set()
        mandatory_invalid = mandatory_hops is not None
    else:
        try:
            mandatory = {_clean(h) for h in mandatory_hops}
            mandatory.discard(None)
            mandatory_invalid = False
        except Exception:
            mandatory, mandatory_invalid = set(), True
    seen: dict[str, Mapping[str, Any]] = {}
    incomplete_reasons: list[str] = []
    if mandatory_invalid:
        incomplete_reasons.append("invalid_mandatory_hops")
    if receipts is None or isinstance(receipts, (str, bytes, Mapping)):
        receipt_items = []
        if receipts is not None:
            incomplete_reasons.append("invalid_receipts")
    else:
        try:
            receipt_items = list(receipts)
        except Exception:
            receipt_items = []
            incomplete_reasons.append("invalid_receipts")
    for receipt in receipt_items:
        if not isinstance(receipt, Mapping):
            incomplete_reasons.append("malformed_receipt")
            continue
        request_id = _clean(receipt.get("request_id"))
        if request_id is None:
            incomplete_reasons.append("missing_request_id")
            continue
        normalized = dict(receipt)
        normalized["request_id"] = request_id
        normalized["request_class"] = _clean(receipt.get("request_class"))
        normalized["selected_route"] = _clean(receipt.get("selected_route"))
        normalized["served_route"] = _clean(receipt.get("served_route"))
        if request_id in seen:
            if seen[request_id] != normalized:
                incomplete_reasons.append(f"conflicting_replay:{request_id}")
            continue
        seen[request_id] = normalized

    classes: dict[str, dict[str, Any]] = {}
    by_class: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for receipt in seen.values():
        request_class = receipt.get("request_class")
        if not request_class or not receipt.get("selected_route"):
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
            if hops is not None and not isinstance(hops, (list, tuple)):
                class_incomplete.append(f"malformed_hops:{row['request_id']}")
                continue
            if hops is None:
                class_incomplete.append(f"missing_hops:{row['request_id']}")
                continue
            present = {h.get("name").strip() for h in hops
                       if isinstance(h, Mapping) and isinstance(h.get("name"), str) and h["name"].strip()}
            missing = mandatory - present
            if missing:
                class_incomplete.append(
                    f"missing_hop:{row['request_id']}:{','.join(sorted(missing))}")
            for hop in hops:
                if not isinstance(hop, Mapping) or not isinstance(hop.get("name"), str) or not hop["name"].strip():
                    class_incomplete.append("malformed_hop"); continue
                elapsed = hop.get("elapsed_ms", 0)
                if isinstance(elapsed,bool) or not isinstance(elapsed,(int,float)):
                    class_incomplete.append("invalid_elapsed"); continue
                try: elapsed=float(elapsed)
                except OverflowError:
                    class_incomplete.append("invalid_elapsed"); continue
                if not math.isfinite(elapsed) or elapsed < 0:
                    class_incomplete.append("invalid_elapsed"); continue
                hop_totals[hop["name"].strip()] += elapsed
                hop_requests[hop["name"].strip()].append(row["request_id"])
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
