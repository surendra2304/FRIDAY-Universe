"""Read-only comparison of declared ingress routes to an authorized manifest."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class IngressManifestReport:
    status: str
    matched_static_declarations: bool
    unexpected_public: tuple[str, ...]
    obsolete_entries: tuple[str, ...]
    missing_declarations: tuple[str, ...]
    unapproved_declarations: tuple[str, ...]
    missing_facts: tuple[str, ...]
    external_test_performed: bool = False


def _route_key(row: Mapping[str, Any]) -> tuple[str, str] | None:
    service, path = row.get("service"), row.get("path")
    if not isinstance(service, str) or not service.strip():
        return None
    if not isinstance(path, str) or not path.startswith("/") or ".." in path.split("/"):
        return None
    return service.strip(), path.rstrip("/") or "/"


def _route_label(row: Mapping[str, Any]) -> str:
    key = _route_key(row)
    return f"{key[0]}:{key[1]}" if key else "<invalid-route>"


def compare_ingress_manifest(
    *,
    allowlist: Sequence[Mapping[str, Any]],
    declarations: Sequence[Mapping[str, Any]] | None,
    retired_entries: Sequence[Mapping[str, Any]] = (),
    manifest_present: bool = True,
) -> IngressManifestReport:
    """Compare local route declarations; this function never probes or applies."""
    if not manifest_present or declarations is None:
        return IngressManifestReport(
            "unknown_missing_manifest", False, (), (), (), (),
            ("declaration manifest is absent",),
        )
    missing_facts: list[str] = []
    expected: dict[tuple[str, str], Mapping[str, Any]] = {}
    declared: dict[tuple[str, str], Mapping[str, Any]] = {}
    retired: set[tuple[str, str]] = set()

    for row in allowlist:
        key = _route_key(row)
        if key is None:
            missing_facts.append("allowlist contains an invalid route identity")
            continue
        if not row.get("exposure") or not row.get("upstream"):
            missing_facts.append(f"allowlist route lacks exposure or upstream: {_route_label(row)}")
        expected[key] = row
    for row in declarations:
        key = _route_key(row)
        if key is None:
            missing_facts.append("declaration contains an invalid route identity")
            continue
        if not row.get("exposure") or not row.get("upstream"):
            missing_facts.append(f"declaration lacks exposure or upstream: {_route_label(row)}")
        if key in declared:
            missing_facts.append(f"duplicate declaration: {_route_label(row)}")
        declared[key] = row
    for row in retired_entries:
        key = _route_key(row)
        if key is None:
            missing_facts.append("retired entry has an invalid route identity")
            continue
        retired.add(key)

    unexpected_public = []
    obsolete = []
    unapproved = []
    for key, row in declared.items():
        label = f"{key[0]}:{key[1]}"
        policy = expected.get(key)
        if key in retired:
            obsolete.append(label)
            continue
        if policy is None:
            unapproved.append(label)
            continue
        if str(row.get("exposure", "")).lower() == "public" and str(policy.get("exposure", "")).lower() in {"private", "internal"}:
            unexpected_public.append(label)
        elif row.get("exposure") != policy.get("exposure") or row.get("upstream") != policy.get("upstream"):
            unapproved.append(label)

    missing = [f"{service}:{path}" for (service, path) in expected if (service, path) not in declared]
    matched = not any((unexpected_public, obsolete, missing, unapproved, missing_facts))
    if matched:
        status = "matched_static_declarations"
    elif missing_facts:
        status = "incomplete_static_evidence"
    else:
        status = "static_deviations_found"
    return IngressManifestReport(
        status=status,
        matched_static_declarations=matched,
        unexpected_public=tuple(sorted(unexpected_public)),
        obsolete_entries=tuple(sorted(obsolete)),
        missing_declarations=tuple(sorted(missing)),
        unapproved_declarations=tuple(sorted(unapproved)),
        missing_facts=tuple(sorted(set(missing_facts))),
        external_test_performed=False,
    )
