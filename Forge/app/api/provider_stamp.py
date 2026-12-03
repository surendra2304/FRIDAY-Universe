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
absence of a stamp IS the clean signal.
"""

from __future__ import annotations

from typing import Any

from app.core.logging import get_logger

logger = get_logger("api.provider_stamp")

#: Audit event type written by OrchestratorCore._record_provider_degradation.
PROVIDER_DEGRADED_EVENT = "task.provider_degraded"

#: Label used when a degraded node carries no provider label — the same
#: default the orchestrator's recorder uses.
_UNKNOWN_PROVIDER_LABEL = "mock/direct"


def _stamp_from_labels(labels: list[str]) -> dict[str, Any] | None:
    """Normalize an ordered provider-label list to a stamp, or None if empty."""
    seen: list[str] = []
    for label in labels:
        if label and label not in seen:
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
    if not isinstance(payload, dict):
        return None
    providers = payload.get("providers")
    if isinstance(providers, list):
        return _stamp_from_labels([str(p) for p in providers])
    provider = payload.get("provider")
    if isinstance(provider, str) and provider:
        return _stamp_from_labels([provider])
    return None


async def get_provider_stamp(store: Any, task_id: str) -> dict[str, Any] | None:
    """Return the FRG-009 provider stamp for a task, or None for a clean build.

    Primary source: the latest ``task.provider_degraded`` audit event (the
    orchestrator records it before the COMPLETED transition, so it exists by
    the time any completion read runs). Fallback: the latest task graph's
    node results carrying ``generation_degraded`` — the same scan the
    recorder performs — so tasks that completed before the event existed
    still disclose. A stamp read must never break status polling: any store
    failure degrades to None (logged at debug).
    """
    try:
        get_trail = getattr(store, "get_audit_trail", None)
        if get_trail is not None:
            stamp: dict[str, Any] | None = None
            for event in await get_trail(task_id):
                if getattr(event, "event_type", None) != PROVIDER_DEGRADED_EVENT:
                    continue
                candidate = _stamp_from_event_payload(getattr(event, "payload", None))
                if candidate is not None:
                    stamp = candidate
            if stamp is not None:
                return stamp
    except Exception as exc:  # noqa: BLE001 - stamp read must not break polling
        logger.debug(f"Provider-stamp audit read failed for task {task_id}: {exc}")
        return None

    try:
        get_graph = getattr(store, "get_latest_task_graph_for_project", None)
        if get_graph is None:
            return None
        graph = await get_graph(task_id)
        if graph is None:
            return None
        labels: list[str] = []
        for node in (getattr(graph, "nodes", None) or {}).values():
            result = getattr(node, "result", None)
            if isinstance(result, dict) and result.get("generation_degraded"):
                labels.append(result.get("provider") or _UNKNOWN_PROVIDER_LABEL)
        return _stamp_from_labels(labels)
    except Exception as exc:  # noqa: BLE001 - stamp read must not break polling
        logger.debug(f"Provider-stamp graph read failed for task {task_id}: {exc}")
        return None
