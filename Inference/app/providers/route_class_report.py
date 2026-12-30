"""UTP-129: route outcomes and deadlines separately by request class.

Counts and rates use observed distinct receipts only (deduped by
request_id; replays do not inflate denominators). Deadline and hop
contributions trace to matching requests. Missing class or mandatory
hop evidence marks the report incomplete — never a normal zero.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import islice
import math
import re
import urllib.parse
import unicodedata
from typing import Any, Iterable, Mapping


def route_class_report(
    receipts: Iterable[Mapping[str, Any]],
    *,
    mandatory_hops: Iterable[str] = (),
) -> dict[str, Any]:
    def _clean(value):
        if type(value) is not str or not value.strip() or len(value) > 512:
            return None
        value = value.strip()
        if any(unicodedata.category(c).startswith("C") for c in value):
            return None
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return None
        if all(unicodedata.category(c).startswith("M") for c in value):
            return None
        folded = value
        for _ in range(3):
            decoded = urllib.parse.unquote(folded)
            if decoded == folded:
                break
            folded = decoded
        lookalikes = str.maketrans({
            "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
            "\u0441": "c", "\u0445": "x", "\u0456": "i", "\u0455": "s",
            "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
        })
        folded = unicodedata.normalize("NFKC", folded).translate(lookalikes)
        folded = "".join(c for c in unicodedata.normalize("NFKD", folded)
                         if not unicodedata.category(c).startswith("M"))
        lower = folded.lower()
        if re.fullmatch(r"(?:secretary(?:[-_ ]?\d+)?|(?:password|api[-_ ]?key|access[-_ ]?token)[-_ ]?\d+)", lower):
            return value
        compact = re.sub(r"[^a-z0-9]+", "", lower)
        if re.fullmatch(r"(?:secret|token|auth|key|pwd|credential)\d+", compact):
            return None
        if any(word in compact for word in ("secret", "credential")):
            return None
        if re.search(r"(?:^|[^a-z0-9])(?:sk|ghp|gho|github_pat|xox[baprs]|akia|aiza)(?:[-_.]|\d)", lower):
            return None
        if re.fullmatch(r"[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}", folded):
            return None
        if any(word in compact for word in (
                "apikey", "accesstoken", "authtoken", "bearertoken",
                "password", "passwd", "privatekey", "secretkey",
                "clientsecret", "authorization")):
            return None
        if re.fullmatch(r"[A-Za-z0-9_-]{24,}", folded):
            return None
        return value
    if mandatory_hops is None or isinstance(mandatory_hops, (str, bytes, Mapping)):
        mandatory = set()
        mandatory_invalid = True  # explicit None is invalid; default is ()
    else:
        try:
            # Bounded consumption: never materialize an unbounded iterable.
            # One extra item proves overflow without draining a generator.
            items = list(islice(mandatory_hops, 1001))
            if len(items) > 1000:
                mandatory, mandatory_invalid = set(), True
            else:
                mandatory = {_clean(h) for h in items}
                mandatory_invalid = None in mandatory
                mandatory.discard(None)
        except Exception:
            mandatory, mandatory_invalid = set(), True
    seen: dict[str, Mapping[str, Any]] = {}
    incomplete_reasons: list[str] = []
    if mandatory_invalid:
        incomplete_reasons.append("invalid_mandatory_hops")
    if receipts is None or isinstance(receipts, (str, bytes, Mapping)):
        receipt_items = []
        incomplete_reasons.append("invalid_receipts" if receipts is not None else "missing_receipts")
    else:
        try:
            # Bounded consumption: at most 10001 items are pulled, so an
            # infinite/oversize generator cannot hang or OOM before the
            # truncation disposition is recorded.
            receipt_items = list(islice(receipts, 10001))
            if len(receipt_items) > 10000:
                receipt_items = receipt_items[:10000]
                incomplete_reasons.append("receipts_truncated")
            if not receipt_items:
                incomplete_reasons.append("missing_receipts")
        except Exception:
            receipt_items = []
            incomplete_reasons.append("invalid_receipts")
    for receipt in receipt_items:
        if not isinstance(receipt, Mapping):
            incomplete_reasons.append("malformed_receipt")
            continue
        try:
            receipt = dict(receipt.items())
            request_id = _clean(receipt.get("request_id"))
        except Exception:
            incomplete_reasons.append("malformed_receipt")
            continue
        if request_id is None:
            incomplete_reasons.append("missing_request_id")
            continue
        normalized = dict(receipt)
        normalized["request_id"] = request_id
        normalized["request_class"] = _clean(receipt.get("request_class"))
        normalized["selected_route"] = _clean(receipt.get("selected_route"))
        normalized["served_route"] = _clean(receipt.get("served_route"))
        _hops = receipt.get("hops")
        if isinstance(_hops, (list, tuple)):
            def _norm_hop(h):
                if not isinstance(h, Mapping):
                    return h
                try:
                    return {**dict(h.items()), "name": _clean(h.get("name"))}
                except Exception:
                    return {"name": None}
            normalized["hops"] = [_norm_hop(h) for h in _hops[:1001]]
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
        deadline_met = 0
        deadline_missed = 0
        hop_totals: Counter[str] = Counter()
        hop_requests: dict[str, list[str]] = defaultdict(list)
        class_incomplete = []
        for row in rows:
            for field in ("fallback", "timeout"):
                if field in row and not isinstance(row.get(field), bool):
                    class_incomplete.append(f"invalid_{field}:{row['request_id']}")
            if row.get("timeout") is not True and not row.get("served_route"):
                class_incomplete.append(f"missing_served_route:{row['request_id']}")
            if row.get("served_route") and row.get("selected_route") and row["served_route"] != row["selected_route"] and row.get("fallback") is not True:
                class_incomplete.append(f"route_mismatch:{row['request_id']}")
            if row.get("fallback") is True and row.get("served_route") \
                    and row["served_route"] == row.get("selected_route"):
                class_incomplete.append(f"contradictory_fallback:{row['request_id']}")
            deadline = row.get("deadline_ms")
            total_elapsed = row.get("total_elapsed_ms", row.get("elapsed_ms"))
            if type(deadline) not in (int, float) or type(total_elapsed) not in (int, float):
                class_incomplete.append(f"missing_deadline:{row['request_id']}")
            else:
                try:
                    d, t = float(deadline), float(total_elapsed)
                except OverflowError:
                    class_incomplete.append(f"missing_deadline:{row['request_id']}")
                else:
                    if not (math.isfinite(d) and math.isfinite(t) and d >= 0 and t >= 0):
                        class_incomplete.append(f"missing_deadline:{row['request_id']}")
                    else:
                        met = t <= d
                        if "deadline_met" in row and (
                                type(row.get("deadline_met")) is not bool
                                or row.get("deadline_met") is not met):
                            class_incomplete.append(
                                f"contradictory_deadline_met:{row['request_id']}")
                        if row.get("timeout") is True and met:
                            class_incomplete.append(
                                f"contradictory_timeout:{row['request_id']}")
                        if met:
                            deadline_met += 1
                        else:
                            deadline_missed += 1
            hops = row.get("hops")
            if hops is not None and not isinstance(hops, (list, tuple)):
                class_incomplete.append(f"malformed_hops:{row['request_id']}")
                continue
            if hops is None:
                class_incomplete.append(f"missing_hops:{row['request_id']}")
                continue
            if len(hops) > 1000:
                class_incomplete.append(f"hops_truncated:{row['request_id']}")
                hops = hops[:1000]
            hop_rows = []
            for h in hops:
                if not isinstance(h, Mapping):
                    hop_rows.append(None)
                    continue
                try:
                    hop_rows.append(dict(h.items()))
                except Exception:
                    hop_rows.append(None)
            present = {_clean(h.get("name")) for h in hop_rows
                       if h is not None}
            present.discard(None)
            missing = mandatory - present
            if missing:
                class_incomplete.append(
                    f"missing_hop:{row['request_id']}:{','.join(sorted(missing))}")
            seen_hops = set()
            hop_sum = 0.0
            for hop in hop_rows:
                if hop is None or _clean(hop.get("name")) is None:
                    class_incomplete.append("malformed_hop"); continue
                hname = _clean(hop["name"])
                if hname in seen_hops:
                    class_incomplete.append("duplicate_hop"); continue
                seen_hops.add(hname)
                if "elapsed_ms" not in hop:
                    class_incomplete.append("missing_elapsed"); continue
                elapsed = hop.get("elapsed_ms")
                if type(elapsed) not in (int,float):
                    class_incomplete.append("invalid_elapsed"); continue
                try: elapsed=float(elapsed)
                except OverflowError:
                    class_incomplete.append("invalid_elapsed"); continue
                if not math.isfinite(elapsed) or elapsed < 0:
                    class_incomplete.append("invalid_elapsed"); continue
                new_total = hop_totals[hname] + elapsed
                if not math.isfinite(new_total):
                    class_incomplete.append("invalid_elapsed"); continue
                hop_totals[hname] = new_total
                hop_sum += elapsed
                if row["request_id"] not in hop_requests[hname]:
                    hop_requests[hname].append(row["request_id"])
            _total = row.get("total_elapsed_ms", row.get("elapsed_ms"))
            if type(_total) in (int, float):
                try:
                    _total_f = float(_total)
                except OverflowError:
                    _total_f = None
                if _total_f is not None and math.isfinite(_total_f) \
                        and hop_sum > _total_f + 1e-9:
                    class_incomplete.append(
                        f"contradictory_hop_sum:{row['request_id']}")
        classes[request_class] = {
            "denominator": denominator,
            "selected_routes": dict(Counter(r.get("selected_route") for r in rows)),
            "served_routes": dict(Counter(r.get("served_route") for r in rows)),
            "fallback_count": fallback,
            "fallback_rate": fallback / denominator if denominator else None,
            "timeout_count": timeouts,
            "timeout_rate": timeouts / denominator if denominator else None,
            "deadline_met_count": deadline_met,
            "deadline_missed_count": deadline_missed,
            "deadline_met_rate": deadline_met / denominator if denominator else None,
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
