"""UTP-235: compare declared private ingress with a local manifest.

Offline declarative comparison only: no sockets, no probing, no
firewall/host/router change, no recommendation applied. Labels stay
distinct: unexpected public declarations, obsolete entries, and
missing facts are reported separately; a missing manifest is never
reported secure, and matching declarations are not an external test.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping


def compare_ingress(
    *,
    authorized_routes: Iterable[str],
    declared: Iterable[Mapping[str, Any]] | None,
    retired_routes: Iterable[str] = (),
    manifest_present: bool = True,
) -> dict[str, Any]:
    def _routes(v):
        if isinstance(v, (str, bytes)) or v is None:
            return None
        try:
            items = list(v)
        except TypeError:
            return None
        def _ok(x):
            if not isinstance(x, str) or not x.strip():
                return False
            try:
                x.encode()
            except UnicodeEncodeError:
                return False
            return True
        if not all(_ok(x) for x in items):
            return None
        return {x.strip() for x in items}
    authorized = _routes(authorized_routes)
    retired = _routes(retired_routes)
    if authorized is None or retired is None:
        return {"status": "missing_evidence", "secure": False,
                "external_test": False, "unexpected_public": [],
                "obsolete_entries": [], "missing_facts": ["authorized_routes"],
                "matching": [], "changes_applied": 0}
    if manifest_present is not True or declared is None:
        return {
            "status": "missing_evidence",
            "secure": False,
            "external_test": False,
            "unexpected_public": [],
            "obsolete_entries": [],
            "missing_facts": ["configuration_manifest"],
            "matching": [],
            "changes_applied": 0,
        }
    if isinstance(declared, (str, bytes, Mapping)):
        declared = [declared]
    else:
        try:
            declared = list(declared)
        except TypeError:
            declared = [declared]
    unexpected_public, obsolete, missing_facts, matching = [], [], [], []
    for entry in declared:
        if not isinstance(entry, Mapping):
            missing_facts.append("malformed_entry")
            continue
        route = entry.get("route")
        exposure = entry.get("exposure")
        if isinstance(route, str):
            route = route.strip()
        if isinstance(exposure, str):
            exposure = exposure.strip()
        try:
            route_ok = isinstance(route, str) and bool(route) and bool(route.encode())
        except UnicodeEncodeError:
            route_ok = False
        if not route_ok or exposure not in ("private", "public"):
            missing_facts.append(str(route or "unnamed_route"))
            continue
        if route in retired:
            obsolete.append(route)
        elif exposure == "public":
            # Authorized route declared public is still an unexpected
            # public declaration, never a match.
            unexpected_public.append(route)
        elif route in authorized:
            matching.append(route)
        else:
            # Unauthorized private route: flagged, not matching.
            unexpected_public.append(route)
    missing_facts.extend(sorted(authorized - {
        e.get("route").strip() for e in declared
        if isinstance(e, Mapping) and isinstance(e.get("route"), str)}))
    status = "deviations_found" if (unexpected_public or obsolete
                                     or missing_facts) else "matching"
    return {
        "status": status,
        "secure": False,  # declaration match is not an external test
        "external_test": False,
        "unexpected_public": sorted(set(unexpected_public)),
        "obsolete_entries": sorted(set(obsolete)),
        "missing_facts": sorted(set(missing_facts)),
        "matching": sorted(set(matching)),
        "changes_applied": 0,
    }
