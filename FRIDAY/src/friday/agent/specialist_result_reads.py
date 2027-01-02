"""Bounded Cortex registry reader (author fix of PR #4910).

The cumulative receipt-review stack (#4910 bottom, then #4911/#4912)
carries the full specialist reader implementation in
``specialist_result_reads_impl``. This module re-exports it and
replaces ``_cortex`` with a bounded version: property rows and
name/target strings are bounded before first-five display, so an
unbounded registry payload cannot force unbounded validation or
echo. Stratex remains demo/paper only; no live or profit claim.
"""
from __future__ import annotations

import re

from . import specialist_result_reads_impl as _impl
from .specialist_result_reads_impl import *  # noqa: F401,F403
from .specialist_result_reads_impl import (
    PartialRead,
    ReadError,
    _display_value,
    _get_json,
    _safe_text,
)

_MAX_CORTEX_ROWS = 500
_MAX_CORTEX_TEXT = 500


async def _cortex(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/properties", headers)
    fields = {"evidence_scope", "registry_storage", "owner_identity_verified",
              "website_ownership_verified", "live_health_verified",
              "total_properties", "properties"}
    if (not isinstance(obj, dict) or set(obj) != fields
            or obj.get("evidence_scope") != "registry_only"
            or obj.get("registry_storage") != "process_local"
            or any(obj.get(field) is not False for field in (
                "owner_identity_verified", "website_ownership_verified",
                "live_health_verified"))):
        raise ReadError("process-local Cortex registry evidence scope unverified")
    rows = obj["properties"]
    if (not isinstance(rows, list) or len(rows) > _MAX_CORTEX_ROWS
            or type(obj.get("total_properties")) is not int
            or obj["total_properties"] != len(rows)):
        raise ReadError("governed property registry count not verified")
    prefix = (f"Cortex process-local registry returned {len(rows)} governed "
              "properties; not a durable or complete fleet inventory. "
              "Registry membership is not owner registration, website "
              "ownership, live website health or decision execution. "
              "No new task was dispatched.")
    if not rows:
        return prefix + " No registry entries were returned."
    labels = {"placeholder_seed": "placeholder seed, not owner registered",
              "configured_seed": "configured seed, not owner registered",
              "registered": "service registration, not ownership/live proof",
              "unverified": "registry provenance unverified"}
    seen = set()
    lines = []
    partial = False
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ReadError("invalid governed property")
        ident, provenance = row.get("property_id"), row.get("registry_source")
        if (not isinstance(ident, str)
                or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", ident)
                or ident in seen):
            raise ReadError("invalid or duplicate governed property identifier")
        seen.add(ident)
        name, target = row.get("name"), row.get("target_environment")
        if (not isinstance(name, str) or not name.strip()
                or len(name) > _MAX_CORTEX_TEXT
                or not isinstance(target, str) or not target.strip()
                or len(target) > _MAX_CORTEX_TEXT
                or not isinstance(provenance, str)
                or provenance not in labels):
            raise ReadError("governed property metadata or provenance invalid")
        if provenance == "unverified":
            partial = True
        if index < 5:
            lines.append(
                f"- {ident}: {_safe_text(name, 100)} "
                f"({_display_value(target)}; {labels[provenance]}).")
    answer = prefix + "\nFirst five entries below (if returned):\n" + "\n".join(lines)
    if partial:
        raise PartialRead(
            answer + "\nAt least one returned registry entry has "
                     "unverified provenance.")
    return answer


# Internal dispatch in the implementation module resolves _cortex as a
# module global at call time; point it at the bounded version.
_impl._cortex = _cortex
