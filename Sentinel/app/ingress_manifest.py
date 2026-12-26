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
import re
import unicodedata

MAX_ROUTE_LENGTH = 256
MAX_ENTRIES = 1000

# Routes are plain ASCII identifiers. Non-ASCII / zero-width /
# normalization shadow spellings are invalid, never silently
# equated with (or echoed beside) a real route; case variants stay
# distinct routes and therefore deviate rather than match.
_ROUTE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._~:/@%+\-]*$")
# Secret-shaped strings are never valid routes and never echoed.
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|gh[pousr]_[A-Za-z0-9]{8,}|github_pat_|"
    r"AKIA[0-9A-Z]{16}|xox[baprs]-|AIza[0-9A-Za-z_\-]{20,}|"
    r"password|passwd|secret|token|api[_\-]?key|bearer)",
    re.IGNORECASE)


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})


def _credential_shaped(value):
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    if _SECRET_RE.search(folded):
        return True
    import urllib.parse
    decoded = urllib.parse.unquote(folded)
    if decoded != folded and _SECRET_RE.search(decoded):
        return True
    skeleton = re.sub(r"[^a-z0-9]+", "", decoded.casefold())
    return any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj"))


def _clean_route(value: Any) -> str | None:
    """Return the stripped route, or None if it is not a usable route."""
    # Exact str only: a str subclass can carry hostile
    # strip()/__eq__/__hash__ into route sets and raise raw
    # (possibly with secret text). Subclasses are invalid input.
    if type(value) is not str:
        return None
    try:
        route = value.strip()
        if not route or len(route) > MAX_ROUTE_LENGTH:
            return None
        # Reject surrogates/control/non-ASCII shadow spellings and
        # secret-shaped strings; labelled by callers, never echoed.
        route.encode("ascii")
        if not _ROUTE_RE.match(route) or _credential_shaped(route):
            return None
    except BaseException:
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
    except BaseException:
        return None
    items: list[Any] = []
    try:
        for item in iterator:
            items.append(item)
            if len(items) > MAX_ENTRIES:
                return None
    except BaseException:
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
        except BaseException:
            # Hostile mapping: labelled, never raised.
            missing_facts.append("malformed_entry")
            continue
        route = _clean_route(raw_route)
        if route is None:
            # Never echo an invalid route (surrogate / oversize).
            missing_facts.append("unnamed_route")
            continue
        declared_routes.add(route)
        # Exact str only, same hostile-subclass reasoning as routes.
        exposure = (raw_exposure.strip()
                    if type(raw_exposure) is str else None)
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
            if seen == {"public"}:
                # A retired route declared public keeps BOTH labels:
                # obsolete and unexpected_public (highest-risk case).
                unexpected_public.append(route)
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
