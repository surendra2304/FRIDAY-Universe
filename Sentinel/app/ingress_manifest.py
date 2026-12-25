"""UTP-235: compare declared private ingress with a local manifest.

Offline declarative comparison only: no sockets, no probing, no
firewall/host/router change, no recommendation applied. Labels stay
distinct: unexpected public declarations, obsolete entries, and
missing facts are reported separately; a missing manifest is never
reported secure, and matching declarations are not an external test.

Malformed or hostile input is reported as missing evidence / missing
facts, never raised and never echoed back unbounded: invalid routes
(including surrogates and oversize strings) are labelled, not copied
into the result.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

MAX_ROUTE_LENGTH = 256
MAX_ENTRIES = 1000


def _clean_route(value: Any) -> str | None:
    """Return the stripped route, or None if it is not a usable route."""
    if not isinstance(value, str):
        return None
    try:
        route = value.strip()
        if not route or len(route) > MAX_ROUTE_LENGTH:
            return None
        # Reject surrogates (UTF-8 crash downstream) and control chars.
        route.encode("utf-8")
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in route):
            return None
    except Exception:
        return None
    return route


def _bounded_items(value: Any) -> list[Any] | None:
    """Materialise an iterable with a bound; None on any failure.

    Bare strings/bytes and mappings are not route/entry collections
    (a dict must not be read by its keys), and a hostile iterable
    that raises mid-iteration is invalid input, not an exception.
    """
    if value is None or isinstance(value, (str, bytes, Mapping)):
        return None
    try:
        iterator = iter(value)
    except Exception:
        return None
    items: list[Any] = []
    try:
        for item in iterator:
            items.append(item)
            if len(items) > MAX_ENTRIES:
                return None
    except Exception:
        return None
    return items


def _routes(value: Any) -> set[str] | None:
    items = _bounded_items(value)
    if items is None:
        return None
    routes: set[str] = set()
    for item in items:
        route = _clean_route(item)
        if route is None:
            return None
        routes.add(route)
    return routes


def _result(status: str, *, unexpected: Any = (), obsolete: Any = (),
            missing: Any = (), matching: Any = ()) -> dict[str, Any]:
    return {
        "status": status,
        "secure": False,  # declaration match is not an external test
        "external_test": False,
        "unexpected_public": sorted(set(unexpected)),
        "obsolete_entries": sorted(set(obsolete)),
        "missing_facts": sorted(set(missing)),
        "matching": sorted(set(matching)),
        "changes_applied": 0,
    }


def compare_ingress(
    *,
    authorized_routes: Iterable[str],
    declared: Iterable[Mapping[str, Any]] | None,
    retired_routes: Iterable[str] = (),
    manifest_present: bool = True,
) -> dict[str, Any]:
    authorized = _routes(authorized_routes)
    retired = _routes(retired_routes)
    if authorized is None or retired is None:
        # Name the input that is actually invalid: an invalid
        # retired_routes is not a missing authorized_routes.
        missing = []
        if authorized is None:
            missing.append("authorized_routes")
        if retired is None:
            missing.append("retired_routes")
        return _result("missing_evidence", missing=missing)
    if manifest_present is not True or declared is None:
        return _result("missing_evidence", missing=["configuration_manifest"])
    if isinstance(declared, Mapping):
        entries: list[Any] | None = [declared]
    else:
        entries = _bounded_items(declared)
    if entries is None:
        return _result("missing_evidence", missing=["configuration_manifest"])
    if not authorized and not entries:
        # Empty against empty is vacuous, never a match.
        return _result("missing_evidence", missing=["authorized_routes"])

    missing_facts: list[str] = []
    declared_routes: set[str] = set()
    exposures: dict[str, set[str]] = {}
    for entry in entries:
        if not isinstance(entry, Mapping):
            missing_facts.append("malformed_entry")
            continue
        try:
            raw_route = entry.get("route")
            raw_exposure = entry.get("exposure")
        except Exception:
            # Hostile mapping: labelled, never raised.
            missing_facts.append("malformed_entry")
            continue
        route = _clean_route(raw_route)
        if route is None:
            # Never echo an invalid route (surrogate / oversize).
            missing_facts.append("unnamed_route")
            continue
        declared_routes.add(route)
        exposure = raw_exposure.strip() if isinstance(raw_exposure, str) else None
        if exposure not in ("private", "public"):
            missing_facts.append(route)
            continue
        exposures.setdefault(route, set()).add(exposure)

    unexpected_public: list[str] = []
    obsolete: list[str] = []
    matching: list[str] = []
    for route, seen in exposures.items():
        if len(seen) > 1:
            # Conflicting duplicates: never matching, flagged once
            # as unexpected with the conflict as a missing fact.
            unexpected_public.append(route)
            missing_facts.append(route)
        elif route in retired:
            obsolete.append(route)
            if route in authorized:
                # Authorized and retired at once is a conflict.
                missing_facts.append(route)
        elif seen == {"public"}:
            # Authorized route declared public is still an
            # unexpected public declaration, never a match.
            unexpected_public.append(route)
        elif route in authorized:
            matching.append(route)
        else:
            # Unauthorized private route: flagged, not matching.
            unexpected_public.append(route)
    missing_facts.extend(sorted(authorized - declared_routes))
    status = ("deviations_found"
              if (unexpected_public or obsolete or missing_facts)
              else "matching")
    return _result(status, unexpected=unexpected_public, obsolete=obsolete,
                   missing=missing_facts, matching=matching)
