"""UTP-230: self-improvement report with only partial evidence.

Local fixture aggregator over three benign versioned entries: a
baseline, a test-only correction and a measured candidate change.
Baseline and test-only work are labelled as what they are and never
counted as deployed progress. A before-and-after behavior change
links its exact revisions and inputs. Missing diagnostic evidence --
including an unavailable contributor -- remains ``unknown`` in the
report, never filled in as success. No credentials, no private
secrets, no real operator account.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

_KINDS = {"baseline", "test_only", "behavior_change"}


def _present(value: Any) -> bool:
    """Evidence counts only when non-empty (empty str/list/dict = unknown)."""
    if value is None:
        return False
    if isinstance(value, (str, list, tuple, dict, set)):
        return len(value) > 0
    return True


def _entry_view(entry: Any) -> dict[str, Any]:
    if not isinstance(entry, Mapping):
        return {"entry_id": None, "kind": None, "label": "unknown",
                "deployed_progress": False, "evidence_state": "unknown",
                "reason": "non_mapping_entry"}
    kind = entry.get("kind")
    if kind not in _KINDS:
        return {"entry_id": entry.get("entry_id"), "kind": kind,
                "label": "unknown", "deployed_progress": False,
                "evidence_state": "unknown"}
    view: dict[str, Any] = {
        "entry_id": entry.get("entry_id"),
        "kind": kind,
        "revision": entry.get("revision"),
        "deployed_progress": False,
    }
    if kind == "baseline":
        view["label"] = "baseline_diagnostic"
        view["evidence_state"] = (
            "observed" if _present(entry.get("observed"))
            and _present(entry.get("revision")) else "unknown")
        if view["evidence_state"] == "unknown":
            view["label"] = "unknown"
    elif kind == "test_only":
        view["label"] = "test_maintenance_only"
        view["evidence_state"] = (
            "observed" if _present(entry.get("observed")) else "unknown")
    else:
        complete = all(
            _present(entry.get(field))
            for field in ("before_revision", "after_revision", "input",
                          "before_observed", "after_observed"))
        view["label"] = "measured_behavior_change" if complete else "unknown"
        view["evidence_state"] = "observed" if complete else "unknown"
        if complete:
            view["before_revision"] = entry["before_revision"]
            view["after_revision"] = entry["after_revision"]
            view["input"] = entry["input"]
            view["before_observed"] = entry["before_observed"]
            view["after_observed"] = entry["after_observed"]
            view["deployed_progress"] = entry.get("deployed") is True
    return view


def build_report(
    entries: Sequence[Optional[Mapping[str, Any]]],
) -> dict[str, Any]:
    """Aggregate fixture entries; ``None`` is an unavailable contributor."""
    views = []
    if not entries:
        views.append({"entry_id": None, "kind": None, "label": "unknown",
                      "deployed_progress": False,
                      "evidence_state": "unknown",
                      "reason": "no_entries"})
    for entry in entries:
        if entry is None:
            views.append({"entry_id": None, "kind": None,
                          "label": "unknown", "deployed_progress": False,
                          "evidence_state": "unknown",
                          "reason": "contributor_unavailable"})
        else:
            views.append(_entry_view(entry))
    return {
        "entries": views,
        "deployed_progress_count": sum(
            1 for v in views if v["deployed_progress"]),
        "unknown_count": sum(
            1 for v in views if v["evidence_state"] == "unknown"),
        "read_only": True,
    }
