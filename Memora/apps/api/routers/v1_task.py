"""Universal Task Execution Router for Memora (FRIDAY Universe Protocol)."""

from __future__ import annotations

import json
import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from storage.relational.session import get_db, storage_receipt
from storage.relational.models import MemoryType
from core.memory.pipeline.write_service import MemoryWriteService, MemoryPipelineError
from core.memory.pipeline.secret_scanner import SecretDetectedSecurityViolation
from core.memory.pipeline.poison_detector import PoisonMemoryViolation
from core.memory.search_service import SearchService
from core.memory.service import PermissionDeniedError
from apps.api.dependencies import get_actor_header

logger = logging.getLogger(__name__)

task_router = APIRouter(prefix="/v1/task", tags=["Universal Task Protocol"])

_STORE_ACTIONS = {"store", "remember", "add", "record"}
_QUERY_ACTIONS = {"query", "search", "recall", "retrieve", "find", "ask"}


class TaskEnvelopeModel(BaseModel):
    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:12]}", min_length=1, max_length=128)
    source_agent: str = Field(default="friday", min_length=1, max_length=128)
    target_agent: str = Field(default="memora", min_length=1, max_length=128)
    action: str = Field(default="store", min_length=1, max_length=64)
    payload: dict[str, Any] = Field(default_factory=dict)
    priority: str = Field(default="normal", min_length=1, max_length=32)
    created_at: str | None = Field(default=None, max_length=64)
    trace_id: str | None = Field(default=None, max_length=128)

    @field_validator("payload")
    @classmethod
    def validate_payload_size(cls, value: dict[str, Any]) -> dict[str, Any]:
        if len(value) > 32:
            raise ValueError("Task payload may contain at most 32 top-level fields.")
        try:
            encoded_size = len(
                json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                .encode("utf-8")
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("Task payload must contain finite JSON-compatible values.") from exc
        if encoded_size > 128 * 1024:
            raise ValueError("Task payload exceeds the 131072-byte limit.")

        pending = [(value, 0)]
        node_count = 0
        while pending:
            item, depth = pending.pop()
            node_count += 1
            if node_count > 4096 or depth > 16:
                raise ValueError("Task payload nesting or item count exceeds its safety limit.")
            if isinstance(item, dict):
                pending.extend((child, depth + 1) for child in item.values())
            elif isinstance(item, list):
                pending.extend((child, depth + 1) for child in item)
        return value


class TaskResultModel(BaseModel):
    task_id: str
    target_agent: str = "memora"
    status: str = "SUCCESS"
    result: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""
    error: str | None = None
    execution_time_ms: int = 0
    #: Necessary for FRIDAY's mesh to certify completion. A 200 with no receipt is
    #: classified UNVERIFIED: the peer answered but produced no evidence, so the
    #: caller cannot tell work from acknowledgement.
    receipt: "ActionReceiptModel | None" = None


class ActionReceiptModel(BaseModel):
    """Mirror of FRIDAY's ``friday.core.task_envelope.ActionReceipt``."""

    requested_action: str
    target: str
    authorization_decision: str = "AUTHORIZED"
    execution_timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    result: dict[str, Any] = Field(default_factory=dict)
    verification_evidence: dict[str, Any] = Field(default_factory=dict)
    failure_reason: str | None = None


TaskResultModel.model_rebuild()


def _receipt_for(
    envelope: TaskEnvelopeModel, result: TaskResultModel
) -> ActionReceiptModel:
    """Evidence that this exact action on this exact target produced this result.

    ``verification_evidence`` records what Memora actually touched (a persisted
    record id for stores, a recalled count for queries) so the caller is not asked
    to take the summary on trust.
    """
    payload = result.result or {}
    # Storage truth, not a slogan: report what the storage layer actually
    # is (backend / durability), never a hard-coded Oracle/durable claim.
    # Fail-safe: if the receipt is unavailable for any reason, report the
    # unknown state explicitly rather than a durable Oracle write.
    backend, durable, durability = "unknown", False, "unknown"
    try:
        receipt = storage_receipt()
        if isinstance(receipt, dict):
            reported_backend = receipt.get("backend")
            reported_durable = receipt.get("durable")
            reported_durability = receipt.get("durability")
            if (
                isinstance(reported_backend, str) and reported_backend.strip()
                and type(reported_durable) is bool
                and isinstance(reported_durability, str) and reported_durability.strip()
            ):
                backend, durable, durability = reported_backend, reported_durable, reported_durability
    except Exception:  # pragma: no cover - defensive
        # The operation itself already succeeded; preserve its result while
        # refusing to certify storage durability.
        pass
    evidence: dict[str, Any] = {
        "backend": backend,
        "durable": durable,
        "durability": durability,
        "action": envelope.action,
        "task_id": envelope.task_id,
        "evidence_source": "memora.v1.task.execute",
    }
    if "memory_id" in payload:
        evidence["memory_id"] = payload["memory_id"]
        evidence["namespace_path"] = payload.get("namespace_path")
        evidence["owner_agent"] = payload.get("owner_agent")
        evidence["scope"] = payload.get("scope")
        created = payload.get("duplicate") is False
        evidence["memory_created"] = created
        evidence["durable_write"] = durable and created
    if "count" in payload:
        evidence["recalled_count"] = payload["count"]
        evidence["query"] = payload.get("query")
        if "namespace_path" in payload:
            evidence["namespace_path"] = payload["namespace_path"]

    return ActionReceiptModel(
        requested_action=envelope.action,
        target=envelope.target_agent,
        authorization_decision="AUTHORIZED",
        result=dict(payload),
        verification_evidence=evidence,
    )


def _elapsed_ms(t0: float) -> int:
    return int((time.time() - t0) * 1000)


#: HTTP status for each envelope outcome.
#:
#: The endpoint used to return 200 for every result, including failures, because
#: the route pinned status_code=200 and the outcome lived only in the body. A
#: caller that checks the HTTP status - which is the normal thing to do - saw a
#: successful response for a task that did nothing. This is the same class of
#: defect as the original dead write path, which answered 200 with
#: status="ERROR" having stored no memory.
#:
#: The envelope body is unchanged, so callers that parse it keep working; the
#: status code now tells the truth as well.
_HTTP_FOR_STATUS = {
    "SUCCESS": status.HTTP_200_OK,
    "DENIED": status.HTTP_403_FORBIDDEN,
    # 422 as a literal: the named constant was renamed in Starlette
    # (HTTP_422_UNPROCESSABLE_ENTITY -> _CONTENT) and using either name pins the
    # code to one side of that rename or emits a deprecation warning.
    "ERROR": 422,
    "REJECTED": 422,
    "UNAVAILABLE": status.HTTP_503_SERVICE_UNAVAILABLE,
}


def _http_status_for(envelope_status: str) -> int:
    """500 for anything unrecognised, so a new outcome cannot masquerade as 200."""
    return _HTTP_FOR_STATUS.get(envelope_status, status.HTTP_500_INTERNAL_SERVER_ERROR)


@task_router.post("/execute", response_model=TaskResultModel)
def execute_task(
    envelope: TaskEnvelopeModel,
    response: Response,
    db: Session = Depends(get_db),
    actor: str = Depends(get_actor_header),
) -> TaskResultModel:
    """Execute universal task envelope for persistent cognitive memory operations.

    The authenticated caller is authoritative for identity: `source_agent` in the
    envelope is metadata, not a credential, and must never widen the caller's scope.
    """
    t0 = time.time()
    action = envelope.action.lower().strip()

    namespace = envelope.payload.get("target_namespace_path")
    if envelope.target_agent != "memora":
        # A misrouted envelope must never return a receipt that certifies
        # another agent's work, or write/recall data during reconnect.
        result = TaskResultModel(
            task_id=envelope.task_id,
            target_agent="memora",
            status="ERROR",
            error="Task target_agent must be memora.",
            execution_time_ms=_elapsed_ms(t0),
        )
    elif action in (_STORE_ACTIONS | _QUERY_ACTIONS) and namespace is not None and (
        not isinstance(namespace, str) or not namespace.strip() or namespace != namespace.strip()
    ):
        result = TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="target_namespace_path must be a non-blank string without surrounding whitespace.",
            execution_time_ms=_elapsed_ms(t0),
        )
    elif action in _STORE_ACTIONS:
        result = _execute_store(db, envelope, actor, t0)
    elif action in _QUERY_ACTIONS:
        result = _execute_query(db, envelope, actor, t0)
    else:
        result = TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error=f"Unknown action '{envelope.action}'. Expected one of "
                  f"{sorted(_STORE_ACTIONS | _QUERY_ACTIONS)}.",
            execution_time_ms=_elapsed_ms(t0),
        )

    if result.status == "SUCCESS":
        result.receipt = _receipt_for(envelope, result)

    response.status_code = _http_status_for(result.status)
    return result


def _execute_store(
    db: Session,
    envelope: TaskEnvelopeModel,
    actor: str,
    t0: float,
) -> TaskResultModel:
    """Persist a memory through the canonical 10-step write pipeline."""
    payload = envelope.payload
    # Store only an explicit memory, not the task envelope's metadata.
    content = next(
        (
            value
            for key in ("content", "text", "content_text", "query")
            if isinstance(value := payload.get(key), str) and value.strip()
        ),
        None,
    )
    if content is None:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="A non-blank content, text, content_text, or query field is required to store a memory.",
            execution_time_ms=_elapsed_ms(t0),
        )
    if len(content) > 100_000:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="Task memory content exceeds the 100000-character limit.",
            execution_time_ms=_elapsed_ms(t0),
        )
    ns_path = payload.get("target_namespace_path") or f"memora://{actor}/general"
    mtype_str = str(payload.get("memory_type") or payload.get("type") or "observation").lower()

    mtype = MemoryType.EPISODIC
    if "semantic" in mtype_str:
        mtype = MemoryType.SEMANTIC
    elif "procedure" in mtype_str:
        mtype = MemoryType.PROCEDURAL
    elif "experience" in mtype_str:
        mtype = MemoryType.EXPERIENCE
    elif "working" in mtype_str:
        mtype = MemoryType.WORKING

    try:
        write_res = MemoryWriteService.execute_pipeline(
            db=db,
            content_text=content,
            caller_name=actor,
            tenant_id="default",
            target_namespace_path=ns_path,
            memory_type=mtype,
            source=f"agent:{actor}",
            provenance={"task_id": envelope.task_id, "trace_id": envelope.trace_id},
            # No allow_duplicates opt-out (MEM-004 fix): a task store is a
            # FACT write — the same content re-sent under a new task_id /
            # trace_id is the same fact, and the pipeline returns the
            # canonical record (result.duplicate=True, same memory_id)
            # instead of storing a byte-identical copy. The blanket opt-out
            # that used to sit here is what filled production with exact
            # duplicates; occurrence-style writes (skill outcomes, user-model
            # corrections) opt out inside their own services, deliberately.
        )
        record = getattr(write_res, "record", None)
        record_id = getattr(record, "id", None)
        duplicate = getattr(write_res, "is_duplicate", None)
        actual_namespace = getattr(getattr(record, "namespace", None), "path", None)
        owner = getattr(record, "owner_agent", None)
        raw_scope = getattr(record, "scope", None)
        access_scope = getattr(raw_scope, "value", raw_scope)
    except (SecretDetectedSecurityViolation, PoisonMemoryViolation) as exc:
        # A security rejection is a refusal, not a server fault. Report it in-band
        # so the calling agent can act on it, but never as SUCCESS.
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="REJECTED",
            error=f"{type(exc).__name__}: {exc}",
            summary="Write rejected by Memora security policy.",
            execution_time_ms=_elapsed_ms(t0),
        )
    except PermissionDeniedError as exc:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="DENIED",
            error=str(exc),
            summary="Write denied by the Memora policy engine.",
            execution_time_ms=_elapsed_ms(t0),
        )
    except OperationalError:
        # The connection may fail after the commit but before its receipt.
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="UNAVAILABLE",
            error="Memory storage is temporarily unavailable; the write outcome is unconfirmed.",
            execution_time_ms=_elapsed_ms(t0),
        )
    except MemoryPipelineError as exc:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error=str(exc),
            summary="Memory write pipeline rejected the payload.",
            execution_time_ms=_elapsed_ms(t0),
        )

    # The requested namespace is not evidence of where the write landed.
    # This also applies when the storage pipeline reports an existing duplicate.
    if (
        not isinstance(record_id, (str, int, uuid.UUID))
        or isinstance(record_id, bool)
        or not str(record_id).strip()
        or actual_namespace != ns_path
        or type(duplicate) is not bool
        or not isinstance(owner, str) or not owner.strip() or owner != owner.strip()
        or not isinstance(access_scope, str) or not access_scope.strip() or access_scope != access_scope.strip()
    ):
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="UNAVAILABLE",
            error="Memory storage could not verify the write record or outcome; the write outcome is unconfirmed.",
            execution_time_ms=_elapsed_ms(t0),
        )

    lat = _elapsed_ms(t0)
    return TaskResultModel(
        task_id=envelope.task_id,
        target_agent=envelope.target_agent,
        status="SUCCESS",
        result={
            "memory_id": record_id,
            "namespace_path": ns_path,
            "memory_type": mtype.value,
            "owner_agent": owner,
            "scope": access_scope,
            "duplicate": duplicate,
        },
        summary=(
            f"Reused existing memory in {ns_path} ({lat}ms)"
            if duplicate else f"Stored memory into {ns_path} ({lat}ms)"
        ),
        execution_time_ms=lat,
    )


def _execute_query(
    db: Session,
    envelope: TaskEnvelopeModel,
    actor: str,
    t0: float,
) -> TaskResultModel:
    """Recall memories through hybrid search, which enforces the policy gate.

    This previously ran a raw ORM `ilike` over every ACTIVE record with no tenant,
    namespace, or policy filtering, which handed any caller the most recent matches
    from every private namespace in the fabric.
    """
    payload = envelope.payload
    namespace = payload.get("target_namespace_path")
    query = next(
        (
            value.strip()
            for key in ("query", "task_query", "prompt", "content")
            if isinstance(value := payload.get(key), str) and value.strip()
        ),
        "",
    )
    # An explicit malformed limit is not permission to broaden the recall.
    # Default only when absent, then preserve the exact caller bound.
    limit = payload.get("limit", 5)
    if type(limit) is not int or not 1 <= limit <= 100:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="Memory recall limit must be an integer between 1 and 100.",
            execution_time_ms=_elapsed_ms(t0),
        )

    if not query:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="A query, task_query, prompt, or content field is required to recall memories.",
            execution_time_ms=_elapsed_ms(t0),
        )
    if len(query) > 4096:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="ERROR",
            error="Task query exceeds the 4096-character limit.",
            execution_time_ms=_elapsed_ms(t0),
        )

    try:
        results = SearchService.hybrid_search(
            db=db,
            query_text=query,
            actor_name=actor,
            tenant_id="default",
            namespace_path=namespace,
            limit=limit,
        )
    except PermissionDeniedError as exc:
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="DENIED",
            error=str(exc),
            execution_time_ms=_elapsed_ms(t0),
        )
    except OperationalError:
        # Do not turn a storage outage into a verified empty recall.
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="UNAVAILABLE",
            error="Memory storage is temporarily unavailable.",
            execution_time_ms=_elapsed_ms(t0),
        )

    if not isinstance(results, (list, tuple)):
        # An absent or malformed batch is not an authoritative empty search.
        return TaskResultModel(
            task_id=envelope.task_id,
            target_agent=envelope.target_agent,
            status="UNAVAILABLE",
            error="Memory recall returned an invalid results batch.",
            execution_time_ms=_elapsed_ms(t0),
        )

    recalled = []
    seen = {}
    for item in results:
        record = getattr(item, "record", None)
        namespace_path = getattr(getattr(record, "namespace", None), "path", None)
        # Even a broad policy-filtered search needs identifiable provenance
        # for every returned memory. Do not disclose a scope-less record.
        if (
            not isinstance(namespace_path, str)
            or not namespace_path.strip()
            or namespace_path != namespace_path.strip()
            or (namespace is not None and namespace_path != namespace)
        ):
            return TaskResultModel(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status="UNAVAILABLE",
                error="Memory recall could not verify the requested scope.",
                execution_time_ms=_elapsed_ms(t0),
            )

        record_id = getattr(record, "id", None)
        content_text = getattr(record, "content_text", None)
        memory_type = getattr(getattr(record, "memory_type", None), "value", None)
        if (
            not isinstance(record_id, (str, int, uuid.UUID))
            or isinstance(record_id, bool)
            or not str(record_id).strip()
            or not isinstance(content_text, str)
            or not content_text.strip()
            or not isinstance(memory_type, str)
            or not memory_type.strip()
        ):
            # Incomplete storage results cannot substantiate a successful recall.
            return TaskResultModel(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status="UNAVAILABLE",
                error="Memory recall returned an invalid record.",
                execution_time_ms=_elapsed_ms(t0),
            )

        score = getattr(item, "final_score", None)
        if not isinstance(score, (float, int)) or isinstance(score, bool) or not 0.0 <= score <= 1.0:
            # A broken ranking result is not a verified empty or partial recall.
            return TaskResultModel(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status="UNAVAILABLE",
                error="Memory recall returned an invalid ranking result.",
                execution_time_ms=_elapsed_ms(t0),
            )
        key = str(record_id)
        fingerprint = (namespace_path, content_text, memory_type, score)
        if key in seen:
            if seen[key] != fingerprint:
                return TaskResultModel(
                    task_id=envelope.task_id,
                    target_agent=envelope.target_agent,
                    status="UNAVAILABLE",
                    error="Memory recall returned conflicting records for one ID.",
                    execution_time_ms=_elapsed_ms(t0),
                )
            continue
        # The caller's result limit also bounds what the receipt can expose.
        # Refuse inconsistent backend results instead of certifying or returning
        # extra records; identical duplicates have already been accounted for.
        if len(recalled) >= limit:
            return TaskResultModel(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status="UNAVAILABLE",
                error="Memory recall returned more distinct records than requested.",
                execution_time_ms=_elapsed_ms(t0),
            )
        seen[key] = fingerprint
        recalled.append({
            "id": record_id,
            "content_text": content_text,
            "memory_type": memory_type,
            "namespace_path": namespace_path,
            "score": round(float(score), 4),
        })

    lat = _elapsed_ms(t0)
    result = {"count": len(recalled), "memories": recalled, "query": query}
    if namespace is not None:
        result["namespace_path"] = namespace
    return TaskResultModel(
        task_id=envelope.task_id,
        target_agent=envelope.target_agent,
        status="SUCCESS",
        result=result,
        summary=f"Retrieved {len(recalled)} memory item(s) in {lat}ms",
        execution_time_ms=lat,
    )
