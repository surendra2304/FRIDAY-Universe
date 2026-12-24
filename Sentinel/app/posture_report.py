"""Owner-approved posture observations, no setting writes (UTP-218).

Gap this closes: posture items blurred observed concern, not-checked
and owner action, and actions could write settings.

Here each item is fixture-backed and typed, actions are
recommendations only, and settings_written is always zero.
"""

from __future__ import annotations

KINDS = {"observed_concern", "not_checked", "optional_owner_action"}


def posture_report(items, *, known_fixture_ids) -> dict:
    report = []
    for item in items:
        kind = item.get("kind")
        fixture_id = item.get("fixture_id")
        if kind not in KINDS:
            raise ValueError(f"unknown posture kind: {kind!r}")
        if fixture_id not in known_fixture_ids:
            raise ValueError(f"unknown fixture fact: {fixture_id!r}")
        report.append({
            "kind": kind,
            "fixture_id": fixture_id,
            "detail": item.get("detail", ""),
            "recommendation_only": kind == "optional_owner_action",
        })
    return {"items": report, "settings_written": 0}
