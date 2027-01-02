"""FRG-009 provider-stamp disclosure on the background completion path.

TASK-P22-379 (Forge first self-upgrade slice): FRG-038 checkpoint 3 named
this follow-up — the FRG-009 provider stamp (which provider generated the
build; mock/degraded disclosure) no longer appears in any delegate response
after the async ``execute_now`` routing, because it was computed only inside
the deleted inline block. The stamp itself still exists: the orchestrator
records a ``task.provider_degraded`` audit event before the COMPLETED
transition (``OrchestratorCore._record_provider_degradation``), and the DAG
node results carry ``generation_degraded`` + ``provider`` labels.

``get_provider_stamp`` is the single read side for that data. It is used by
``GET /tasks/{id}`` (``TaskDetailResponse.provider_stamp``), the delegate
status endpoint (``TaskResultModel.result["provider_stamp"]``), and the
background completion webhook payload. A clean build reports ``None`` — the
absence of a stamp IS the clean signal. Unavailable evidence returns a
separate explicit unknown stamp, never a clean signal.
"""

from __future__ import annotations

from typing import Any

from app.core.logging import get_logger

logger = get_logger("api.provider_stamp")

#: Audit event type written by OrchestratorCore._record_provider_degradation.
PROVIDER_DEGRADED_EVENT = "task.provider_degraded"

#: A recorded degradation without a valid provider label does not prove
#: which provider ran.
_UNKNOWN_PROVIDER_LABEL = "unknown"


def _stamp_from_labels(labels: list[str]) -> dict[str, Any] | None:
    """Normalize an ordered provider-label list to a stamp, or None if empty."""
    seen: list[str] = []
    for label in labels:
        if isinstance(label, str) and label.strip() and label not in seen:
            seen.append(label)
    if not seen:
        return None
    return {
        "provider": seen[0],
        "providers": seen,
        "generation_degraded": True,
    }


def _stamp_from_event_payload(payload: Any) -> dict[str, Any] | None:
    """Normalize a ``task.provider_degraded`` event payload to a stamp."""
    # The event type itself is recorded evidence of degradation, even
    # when its historical payload cannot identify the provider.
    if isinstance(payload, dict):
        providers = payload.get("providers")
        if isinstance(providers, list):
            stamp = _stamp_from_labels(providers)
            if stamp is not None:
                return stamp
        provider = payload.get("provider")
        if isinstance(provider, str) and provider.strip():
            return _stamp_from_labels([provider])
    return _stamp_from_labels([_UNKNOWN_PROVIDER_LABEL])


def _unavailable_stamp() -> dict[str, Any]:
    return {
        "provider": None,
        "providers": [],
        "generation_degraded": None,
        "verification_status": "unavailable",
    }


async def get_provider_stamp(store: Any, task_id: str) -> dict[str, Any] | None:
    """Return observed degradation, verified clean None, or unknown evidence.

    Attempt both evidence sources as needed. A positive degraded record is
    sufficient; a clean graph alone cannot rule out a missing audit record
    if the audit read failed. Never let an unavailable store masquerade as
    a verified clean build or break task status polling.
    """
    audit_verified = False
    try:
        get_trail = getattr(store, "get_audit_trail", None)
        if get_trail is not None:
            events = await get_trail(task_id)
            if isinstance(events, (list, tuple)):
                audit_verified = True
                stamp: dict[str, Any] | None = None
                for event in events:
                    event_type = getattr(event, "event_type", None)
                    if not isinstance(event_type, str):
                        audit_verified = False
                        continue
                    if event_type == PROVIDER_DEGRADED_EVENT:
                        stamp = _stamp_from_event_payload(getattr(event, "payload", None))
                if stamp is not None:
                    return stamp
    except Exception as exc:  # noqa: BLE001 - status polling remains available
        logger.debug("Provider-stamp audit read failed (%s)", type(exc).__name__)

    try:
        get_graph = getattr(store, "get_latest_task_graph_for_project", None)
        if get_graph is None:
            return _unavailable_stamp()
        graph = await get_graph(task_id)
        nodes = getattr(graph, "nodes", None)
        if not isinstance(nodes, dict) or not nodes:
            return _unavailable_stamp()
        labels: list[str] = []
        graph_verified = True
        for node in nodes.values():
            result = getattr(node, "result", None)
            if not isinstance(result, dict):
                graph_verified = False
                continue
            degraded = result.get("generation_degraded")
            if degraded is True:
                provider = result.get("provider")
                labels.append(provider if isinstance(provider, str) and provider.strip()
                              else _UNKNOWN_PROVIDER_LABEL)
            else:
                # An explicit null/non-boolean marker is unknown, never clean.
                # Missing markers are compatible with older successful nodes,
                # but an empty or incomplete result proves no generation status.
                if "generation_degraded" in result and degraded is not False:
                    graph_verified = False
                    continue
                node_status = getattr(node, "status", None)
                node_status = getattr(node_status, "value", node_status)
                if not result or (node_status is not None and node_status != "COMPLETED"):
                    graph_verified = False
                    continue
                result_status = result.get("status")
                if result_status in ("failed", "error", "running", "pending", "blocked", "cancelled"):
                    graph_verified = False
                    continue
                if node_status != "COMPLETED" and result_status != "success":
                    graph_verified = False
        stamp = _stamp_from_labels(labels)
        if stamp is not None:
            return stamp
        if audit_verified and graph_verified:
            return None
        return _unavailable_stamp()
    except Exception as exc:  # noqa: BLE001 - status polling remains available
        logger.debug("Provider-stamp graph read failed (%s)", type(exc).__name__)
        return _unavailable_stamp()

