"""UTP-235: compare declared private ingress with a local manifest.

Offline declarative comparison only: no sockets, no probing, no
firewall/host/router change, no recommendation applied. Labels stay
distinct: unexpected public declarations, obsolete entries, and
missing facts are reported separately; a missing manifest is never
reported secure, and matching declarations are not an external test.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping
import re, unicodedata


def _credential_shaped(v):
    if type(v) is not str: return False
    import urllib.parse
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj")): return True
    if skeleton in ("token","secret","key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def compare_ingress(
    *,
    authorized_routes: Iterable[str],
    declared: Iterable[Mapping[str, Any]] | None,
    retired_routes: Iterable[str] = (),
    manifest_present: bool = True,
) -> dict[str, Any]:
    authorized = {r for r in (authorized_routes if isinstance(authorized_routes,(list,tuple,set,frozenset)) else []) if type(r) is str and r.strip() and r == r.strip() and len(r) <= 512 and not _credential_shaped(r)}
    retired = {r for r in (retired_routes if isinstance(retired_routes,(list,tuple,set,frozenset)) else []) if type(r) is str and r.strip() and r == r.strip() and len(r) <= 512 and not _credential_shaped(r)}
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
    try:
        declared = list(declared)[:1000]  # materialize once; generators exhaust
    except Exception:
        declared = []
    unexpected_public, obsolete, missing_facts, matching = [], [], [], []
    for entry in [e for e in declared if type(e) is dict]:
        if type(entry.get("route")) is str and len(entry.get("route")) > 512:
            missing_facts.append("unnamed_route"); continue
        _raw_route = entry.get("route")
        route = _raw_route if type(_raw_route) is str and _raw_route == _raw_route.strip() else (None if type(_raw_route) is str else _raw_route)
        exposure = entry.get("exposure").strip().lower() if type(entry.get("exposure")) is str else entry.get("exposure")
        _route_ok = type(route) is str and bool(route) and len(route) <= 512 and not _credential_shaped(route)
        if _route_ok:
            try:
                route.encode()
            except UnicodeEncodeError:
                _route_ok = False
        if not _route_ok or exposure not in ("private", "public"):
            missing_facts.append(route if _route_ok else "unnamed_route")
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
    missing_facts.extend(sorted(authorized - {(e.get("route").strip() if type(e.get("route")) is str and len(e.get("route")) <= 512 else None) for e in declared if type(e) is dict}))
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
