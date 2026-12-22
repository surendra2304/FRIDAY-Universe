"""Owner-only, read-only cloud resource diagnostics. No provider writes or scans."""
from __future__ import annotations

import asyncio
import hmac
import os
import re
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel

from sentinel.modules.cloud.aws_read_diagnostics import read_aws_diagnostics
from sentinel.modules.cloud.oci_read_diagnostics import read_oci_diagnostics

cloud_diagnostics_router = APIRouter(
    prefix="/api/v1/sentinel/cloud-diagnostics", tags=["Owner Cloud Diagnostics"]
)
_READ_TIMEOUT_SECONDS = 10.0
_inflight: asyncio.Task | None = None
_AWS_ID = re.compile(r"i-(?:[0-9a-f]{8}|[0-9a-f]{17})")
_OCI_ID = re.compile(r"ocid1\.instance\.[A-Za-z0-9._-]{1,240}")
_CHECKS = {"ok", "impaired", "initializing", "insufficient-data", "not-applicable"}
_EC2_STATES = {"pending", "running", "shutting-down", "terminated", "stopping", "stopped"}
_OCI_STATES = {"PROVISIONING", "RUNNING", "STARTING", "STOPPING", "STOPPED",
               "CREATING_IMAGE", "MOVING", "TERMINATING", "TERMINATED"}


class DiagnosticResult(BaseModel):
    provider: Literal["aws", "oci"]
    instance_id: str
    status: Literal["verified", "partial", "unverified", "unconfigured", "denied", "unavailable", "busy", "timeout"]
    reason: str
    lifecycle_state: str | None = None
    system_status: str | None = None
    instance_status: str | None = None
    evidence_class: Literal["live_provider_read", "synthetic_fixture", "unverified"]
    provider_verified: bool = False
    checked_at: str
    read_only: Literal[True] = True
    application_health_verified: Literal[False] = False


def require_cloud_diagnostics_owner(
    owner_key: str | None = Header(None, alias="X-Owner-Diagnostics-Key"),
) -> None:
    # Shared Sentinel/FRIDAY service authentication is not proof of owner
    # authorization. Enforce a second, dedicated key even when middleware auth
    # is disabled. The operator controls who receives it; never return it.
    expected = os.getenv("SENTINEL_OWNER_DIAGNOSTICS_KEY", "").strip()
    shared = os.getenv("SENTINEL_API_KEY", "").strip()
    if (len(expected) < 32 or len(set(expected)) < 8
        or expected.lower().startswith(("changeme", "change-me", "replace-me", "replace_with", "example", "demo", "test-key"))
        or (shared and hmac.compare_digest(expected.encode(), shared.encode()))):
        raise HTTPException(503, "Owner cloud diagnostics is not configured.")
    if not owner_key:
        raise HTTPException(401, "Owner diagnostics authorization required.")
    if not hmac.compare_digest(owner_key.encode(), expected.encode()):
        raise HTTPException(403, "Owner diagnostics authorization invalid.")


def _base(provider, instance_id, status):
    reason = {"unconfigured": "diagnostic_scope_or_sdk_unconfigured",
              "denied": "scope_or_provider_access_denied", "timeout": "read_deadline_elapsed",
              "busy": "read_already_in_flight", "partial": "provider_read_incomplete",
              "unverified": "provider_evidence_unverified"}.get(status, "provider_read_failed")
    return DiagnosticResult(provider=provider, instance_id=instance_id, status=status, reason=reason,
                            evidence_class="unverified", checked_at=datetime.now(timezone.utc).isoformat())


def _normalize(provider: str, instance_id: str, data: dict) -> DiagnosticResult:
    if not isinstance(data, dict):
        return _base(provider, instance_id, "unavailable")
    status = data.get("status")
    mapping = {"not_configured": "unconfigured", "unconfigured": "unconfigured",
               "invalid_scope": "denied", "access_denied_or_not_found": "denied",
               "denied": "denied", "partial": "partial", "unverified": "unverified"}
    out = _base(provider, instance_id, mapping.get(status, "unavailable"))
    # Permit only enumerated stable reason codes from the AWS adapter; OCI
    # returns fixed prose which is mapped to a generic status-based reason.
    reason = data.get("reason")
    if provider == "aws" and isinstance(reason, str) and reason in {
        "provider_permission_denied", "provider_auth_unavailable", "aws_sdk_unavailable",
        "aws_account_identity_mismatch", "instance_owner_account_mismatch",
        "requested_instances_outside_approved_scope", "approved_instance_not_found",
        "provider_throttled", "aws_diagnostic_scope_unconfigured",
        "unexpected_instance_in_provider_response", "approved_instances_not_returned",
    }:
        out.reason = reason
    is_fixture = data.get("evidence_class") == "synthetic_fixture"
    if is_fixture:
        out.evidence_class = "synthetic_fixture"
    if provider == "aws":
        rows = data.get("instances")
        if (not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict)
                or rows[0].get("instance_id") != instance_id):
            return out
        row = rows[0]
        lifecycle = row.get("lifecycle_state")
        if not isinstance(lifecycle, str) or lifecycle not in _EC2_STATES:
            return out
        out.lifecycle_state = lifecycle
        for field in ("system_status", "instance_status"):
            value = row.get(field)
            if isinstance(value, str) and value in _CHECKS:
                setattr(out, field, value)
        if status == "ok" and not is_fixture and data.get("provider_verified") is True and data.get("evidence_class") == "live_provider_read":
            out.status = "verified"
            out.reason = "scoped_provider_read_complete"
            out.provider_verified = True
            out.evidence_class = "live_provider_read"
        elif is_fixture and status == "unverified":
            out.status = "unverified"
    else:
        lifecycle = data.get("lifecycleState")
        if data.get("instance_id") != instance_id or not isinstance(lifecycle, str) or lifecycle not in _OCI_STATES:
            return out
        out.lifecycle_state = lifecycle
        if status == "verified" and not is_fixture and data.get("authentication") == "VERIFIED_SCOPED_READ" and data.get("evidence_class") == "oci_get_instance":
            out.status = "verified"
            out.reason = "scoped_provider_read_complete"
            out.provider_verified = True
            out.evidence_class = "live_provider_read"
    return out


def _run_diagnostic(provider: str, instance_id: str) -> DiagnosticResult:
    try:
        result = read_aws_diagnostics([instance_id]) if provider == "aws" else read_oci_diagnostics(instance_id)
        return _normalize(provider, instance_id, result)
    except Exception:
        # Stable response only: never expose provider exception strings.
        return _base(provider, instance_id, "unavailable")


def _finished(task: asyncio.Task):
    global _inflight
    if not task.cancelled():
        task.exception()
    if _inflight is task:
        _inflight = None


@cloud_diagnostics_router.get(
    "/{provider}/{instance_id}", response_model=DiagnosticResult,
    dependencies=[Depends(require_cloud_diagnostics_owner)],
)
async def read_cloud_diagnostics(provider: str, instance_id: str, request: Request, response: Response) -> DiagnosticResult:
    global _inflight
    response.headers["Cache-Control"] = "no-store"
    if provider not in ("aws", "oci") or request.query_params:
        raise HTTPException(422, "Provide only an explicit provider and exact instance ID.")
    pattern = _AWS_ID if provider == "aws" else _OCI_ID
    if not pattern.fullmatch(instance_id):
        raise HTTPException(422, "Malformed instance ID.")
    # A timed-out worker remains bounded to one in-flight read. Do not cancel
    # the underlying SDK thread or start an unbounded retry storm.
    if _inflight is not None and not _inflight.done():
        response.status_code = 503
        response.headers["Retry-After"] = "2"
        return _base(provider, instance_id, "busy")
    _inflight = asyncio.create_task(asyncio.to_thread(_run_diagnostic, provider, instance_id))
    task = _inflight
    task.add_done_callback(_finished)
    done, _ = await asyncio.wait({task}, timeout=_READ_TIMEOUT_SECONDS)
    if not done:
        response.status_code = 503
        response.headers["Retry-After"] = "2"
        return _base(provider, instance_id, "timeout")
    result = task.result()
    response.status_code = (403 if result.status == "denied" else
                            200 if result.status in {"verified", "partial", "unverified"} else 503)
    return result
