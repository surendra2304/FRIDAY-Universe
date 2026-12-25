"""Owner-approved posture observations, no setting writes (UTP-218).

Gap this closes: posture items blurred observed concern, not-checked
and owner action, and actions could write settings.

Here each item is fixture-backed and typed, actions are
recommendations only, and settings_written is always zero.
"""

from __future__ import annotations

from collections.abc import Mapping

KINDS = {"observed_concern", "not_checked", "optional_owner_action"}


def _validated_known_fixture_ids(known_fixture_ids) -> set:
    if isinstance(known_fixture_ids, (str, bytes)) or not isinstance(
            known_fixture_ids, (set, frozenset, list, tuple)):
        raise TypeError(
            "known_fixture_ids must be a set/list of non-blank strings")
    known = set()
    for fixture_id in known_fixture_ids:
        if not isinstance(fixture_id, str) or not fixture_id.strip():
            raise ValueError(
                f"known fixture id must be a non-blank string: {fixture_id!r}")
        known.add(fixture_id)
    return known


def posture_report(items, *, known_fixture_ids) -> dict:
    known = _validated_known_fixture_ids(known_fixture_ids)
    if isinstance(items, (str, bytes, Mapping)):
        raise TypeError("items must be a sequence of mappings")
    report = []
    for item in items:
        if not isinstance(item, Mapping):
            raise TypeError(
                f"posture item must be a mapping: {item!r}")
        kind = item.get("kind")
        fixture_id = item.get("fixture_id")
        detail = item.get("detail", "")
        if not isinstance(detail, str):
            raise TypeError("detail must be a string")
        if not isinstance(kind, str) or kind not in KINDS:
            raise ValueError(f"unknown posture kind: {kind!r}")
        if not isinstance(fixture_id, str) or not fixture_id.strip():
            raise ValueError(
                f"fixture_id must be a non-blank string: {fixture_id!r}")
        if fixture_id not in known:
            raise ValueError(f"unknown fixture fact: {fixture_id!r}")
        report.append({
            "kind": kind,
            "fixture_id": fixture_id,
            "detail": detail,
            "recommendation_only": kind == "optional_owner_action",
        })
    return {"items": report, "settings_written": 0}
