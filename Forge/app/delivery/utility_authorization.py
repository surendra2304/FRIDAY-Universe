"""UTP-242: separate inspect authorization from adapt permission.

Only a permitted local utility, with explicit adapt authorization,
may produce the known output artifact and its matching digest.
Authorization to inspect alone is read-only.  Ref-only and
unknown-license utilities remain read-only and traceable, with zero
transfer or activation, even when adaptation is requested.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Mapping

LICENSE_PERMITTED = "permitted"
LICENSE_REF_ONLY = "ref_only"
LICENSE_UNKNOWN = "unknown"


@dataclass(frozen=True)
class UtilityDecision:
    utility_id: str | None
    inspected: bool
    adapted: bool
    read_only: bool
    artifact: str | None = None
    digest: str | None = None
    transferred: bool = False
    activated: bool = False
    trace: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "utility_id": self.utility_id,
            "inspected": self.inspected,
            "adapted": self.adapted,
            "read_only": self.read_only,
            "artifact": self.artifact,
            "digest": self.digest,
            "transferred": self.transferred,
            "activated": self.activated,
            "trace": list(self.trace),
        }


def evaluate_utility(
    utility: Mapping[str, Any],
    *,
    inspect_authorized: bool,
    adapt_authorized: bool,
) -> UtilityDecision:
    utility_id = utility.get("id")
    utility_id = utility_id if isinstance(utility_id, str) and utility_id else None
    license_state = utility.get("license")
    trace: list[str] = [f"license={license_state!r}"]

    if not inspect_authorized:
        trace.append("inspect not authorized; nothing read")
        return UtilityDecision(
            utility_id=utility_id,
            inspected=False,
            adapted=False,
            read_only=True,
            trace=tuple(trace),
        )

    trace.append("inspected read-only")
    if license_state != LICENSE_PERMITTED:
        trace.append(
            f"{license_state or 'unknown'} license: adaptation refused, "
            "zero transfer, zero activation"
        )
        return UtilityDecision(
            utility_id=utility_id,
            inspected=True,
            adapted=False,
            read_only=True,
            trace=tuple(trace),
        )
    if not adapt_authorized:
        trace.append("inspect authorization does not grant adapt permission")
        return UtilityDecision(
            utility_id=utility_id,
            inspected=True,
            adapted=False,
            read_only=True,
            trace=tuple(trace),
        )

    output = utility.get("known_output")
    if not isinstance(output, str):
        trace.append("known output missing; no artifact produced")
        return UtilityDecision(
            utility_id=utility_id,
            inspected=True,
            adapted=False,
            read_only=True,
            trace=tuple(trace),
        )
    digest = hashlib.sha256(output.encode("utf-8")).hexdigest()
    trace.append("permitted utility adapted locally; artifact produced")
    return UtilityDecision(
        utility_id=utility_id,
        inspected=True,
        adapted=True,
        read_only=False,
        artifact=output,
        digest=digest,
        trace=tuple(trace),
    )
