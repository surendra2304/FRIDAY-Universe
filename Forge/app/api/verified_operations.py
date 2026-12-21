"""Forge verified operations.

A Forge operation must leave a durable record with what was asked, what ran, the
result, and the evidence. Failed or unchecked operations are recorded as failed
or unknown, never as success.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.memory.db import get_db

UTC = timezone.utc

router = APIRouter(tags=["Forge Verified Operations"])


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True)
    return str(value)


def _row_to_record(row: Any) -> dict[str, Any]:
    def _read(field: str) -> Any:
        value = row.get(field)
        if hasattr(value, "read"):
            try:
                value = value.read()
            except Exception:
                pass
        return value

    request_payload = _read("request_payload")
    ran_payload = _read("ran_payload")
    evidence = _read("evidence")
    error_message = _read("error_message")
    try:
        request_payload = json.loads(request_payload) if request_payload else {}
    except (TypeError, json.JSONDecodeError):
        pass
    try:
        ran_payload = json.loads(ran_payload) if ran_payload else {}
    except (TypeError, json.JSONDecodeError):
        pass
    try:
        evidence = json.loads(evidence) if evidence else {}
    except (TypeError, json.JSONDecodeError):
        pass
    return {
        "id": _read("id"),
        "operation": _read("operation"),
        "asked": request_payload,
        "ran": ran_payload,
        "result": _read("result"),
        "evidence": evidence,
        "error": error_message,
        "timestamp": _read("created_at"),
    }


async def _insert_record(db: Any, record: dict[str, Any]) -> None:
    await db.execute(
        """
        INSERT INTO forge_verified_operations
            (id, operation, request_payload, ran_payload, result, evidence, error_message, created_at)
        VALUES
            (:id, :operation, :request_payload, :ran_payload, :result, :evidence, :error_message, :created_at)
        """,
        {
            "id": record["id"],
            "operation": record["operation"],
            "request_payload": json.dumps(record["asked"], sort_keys=True),
            "ran_payload": json.dumps(record["ran"], sort_keys=True),
            "result": record["result"],
            "evidence": json.dumps(record["evidence"], sort_keys=True),
            "error_message": record["error"],
            "created_at": record["timestamp"],
        },
        clob_params=("request_payload", "ran_payload", "evidence", "error_message"),
    )
    await db.commit()


async def _read_record(db: Any, record_id: str) -> dict[str, Any] | None:
    cursor = await db.execute(
        "SELECT * FROM forge_verified_operations WHERE id = :id",
        {"id": record_id},
    )
    row = await cursor.fetchone()
    if row is None:
        return None
    return _row_to_record(row)


def _file_hash(path: str) -> tuple[str, dict[str, Any], str | None]:
    target = Path(path)
    if not target.exists():
        return "failed", {"exists": False, "path": str(target)}, "file not found"
    if not target.is_file():
        return "failed", {"exists": True, "path": str(target), "is_file": False}, "path is not a file"
    digest = hashlib.sha256()
    size = 0
    with target.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
            size += len(chunk)
    return "success", {
        "path": str(target),
        "exists": True,
        "size_bytes": size,
        "sha256": digest.hexdigest(),
    }, None


async def _run_operation(payload: dict[str, Any]) -> dict[str, Any]:
    operation = str(payload.get("operation") or payload.get("action") or payload.get("check") or "").strip().lower()
    timestamp = _utcnow()
    record_id = f"forge_verify_{uuid.uuid4().hex[:12]}"
    asked = dict(payload)

    if not operation:
        result = "unknown"
        ran = {"operation": None}
        evidence = {}
        error = "required input is missing: operation"
    elif operation in {"file_hash", "hash_file", "check_file", "file_check"}:
        path = payload.get("path") or payload.get("file") or payload.get("file_path")
        if not path:
            result = "unknown"
            ran = {"operation": operation}
            evidence = {}
            error = "required input is missing: path"
        else:
            result, evidence, error = _file_hash(str(path))
            ran = {"operation": operation, "path": str(path)}
    else:
        result = "unknown"
        ran = {"operation": operation}
        evidence = {}
        error = f"unsupported operation: {operation}"

    return {
        "id": record_id,
        "operation": operation or "unknown",
        "asked": asked,
        "ran": ran,
        "result": result,
        "evidence": evidence,
        "error": error,
        "timestamp": timestamp,
    }


@router.post("/api/v1/forge/verify")
@router.post("/api/v1/forge/operations/verify")
@router.post("/api/v1/forge/verified-operations")
@router.post("/api/v1/verify")
async def verify_operation(payload: dict[str, Any] | None = None, db: Any = Depends(get_db)):
    payload = payload or {}
    record = await _run_operation(payload)
    await _insert_record(db, record)
    return {
        "record_id": record["id"],
        "id": record["id"],
        "operation": record["operation"],
        "result": record["result"],
        "asked": record["asked"],
        "ran": record["ran"],
        "evidence": record["evidence"],
        "error": record["error"],
        "timestamp": record["timestamp"],
    }


@router.get("/api/v1/forge/verify/{record_id}")
@router.get("/api/v1/forge/operations/verify/{record_id}")
@router.get("/api/v1/forge/verified-operations/{record_id}")
@router.get("/api/v1/verify/{record_id}")
async def get_verified_operation(record_id: str, db: Any = Depends(get_db)):
    record = await _read_record(db, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="verified operation record not found")
    return record
