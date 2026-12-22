"""Scoped, read-only AWS diagnostics for operator-approved EC2 resources.

No credentials are accepted by the caller. The production entry point uses
the AWS SDK's ambient short-lived role/session credential provider chain.
This module does not grant IAM permissions, enumerate resources, check billing,
modify instances, or assert application health.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Sequence

MAX_INSTANCES = 20
_ACCOUNT = re.compile(r"[0-9]{12}")
_REGION = re.compile(r"[a-z]{2}(?:-[a-z0-9]+)+-[0-9]+")
_INSTANCE = re.compile(r"i-(?:[0-9a-f]{8}|[0-9a-f]{17})")
_REQUEST_ID = re.compile(r"[A-Za-z0-9-]{1,128}")
_STATES = {"pending", "running", "shutting-down", "terminated", "stopping", "stopped"}
_CHECK_STATES = {"ok", "impaired", "initializing", "insufficient-data", "not-applicable"}


def _valid_ids(values: object) -> bool:
    return (
        isinstance(values, (list, tuple))
        and 1 <= len(values) <= MAX_INSTANCES
        and all(isinstance(v, str) and _INSTANCE.fullmatch(v) for v in values)
        and len(set(values)) == len(values)
    )


@dataclass(frozen=True)
class AwsDiagnosticScope:
    expected_account: str
    region: str
    allowed_instance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if (
            not isinstance(self.expected_account, str)
            or not _ACCOUNT.fullmatch(self.expected_account)
            or not isinstance(self.region, str)
            or not _REGION.fullmatch(self.region)
            or not isinstance(self.allowed_instance_ids, tuple)
            or not _valid_ids(self.allowed_instance_ids)
        ):
            raise ValueError("Invalid AWS diagnostic scope")

    @classmethod
    def from_environment(cls, env: Mapping[str, str] | None = None) -> "AwsDiagnosticScope":
        settings = os.environ if env is None else env
        return cls(
            expected_account=settings.get("AWS_DIAGNOSTICS_EXPECTED_ACCOUNT", ""),
            region=settings.get("AWS_DIAGNOSTICS_REGION", ""),
            allowed_instance_ids=tuple(
                item.strip() for item in settings.get("AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS", "").split(",")
            ),
        )


def _base(status: str, reason: str, scope: AwsDiagnosticScope | None = None) -> dict:
    return {
        "provider": "aws",
        "operation": "ec2_read_diagnostics",
        "status": status,
        "reason": reason,
        "read_only": True,
        "provider_verified": False,
        "evidence_class": "unverified",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "region": scope.region if scope else None,
        "instances": [],
        "application_health_verified": False,
    }


def _sdk_client_factory() -> Callable[[str, str], Any]:
    # Lazy import: disabled diagnostics cannot trigger SDK credential discovery.
    import boto3
    from botocore.config import Config

    session = boto3.session.Session()

    def client(service: str, region: str):
        return session.client(
            service,
            region_name=region,
            config=Config(
                connect_timeout=3,
                read_timeout=5,
                retries={"mode": "standard", "total_max_attempts": 1},
                ignore_configured_endpoint_urls=True,
            ),
        )

    return client


def _request_id(response: object) -> str | None:
    if not isinstance(response, dict):
        return None
    metadata = response.get("ResponseMetadata")
    if not isinstance(metadata, dict) or metadata.get("HTTPStatusCode") != 200:
        return None
    rid = metadata.get("RequestId")
    return rid if isinstance(rid, str) and _REQUEST_ID.fullmatch(rid) else None


def _error_reason(exc: Exception) -> str:
    # Do not serialize exception text, provider response, endpoint, or credentials.
    response = getattr(exc, "response", None)
    error = response.get("Error") if isinstance(response, dict) else None
    code = error.get("Code") if isinstance(error, dict) else None
    if code in {"AccessDenied", "AccessDeniedException", "UnauthorizedOperation"}:
        return "provider_permission_denied"
    if code in {"ExpiredToken", "ExpiredTokenException", "InvalidClientTokenId", "AuthFailure"}:
        return "provider_auth_unavailable"
    if code == "InvalidInstanceID.NotFound":
        return "approved_instance_not_found"
    if code in {"RequestLimitExceeded", "Throttling", "ThrottlingException"}:
        return "provider_throttled"
    if isinstance(exc, ImportError):
        return "aws_sdk_unavailable"
    if type(exc).__name__ in {"NoCredentialsError", "PartialCredentialsError", "CredentialRetrievalError"}:
        return "provider_auth_unavailable"
    return "provider_read_failed"


def _receipt_scope_matches(identity: dict, expected_account: str) -> bool:
    arn = identity.get("Arn")
    parts = arn.split(":", 5) if isinstance(arn, str) else []
    return (
        identity.get("Account") == expected_account
        and len(parts) == 6
        and parts[0] == "arn"
        and parts[1].startswith("aws")
        and parts[2] in {"iam", "sts"}
        and parts[4] == expected_account
        and bool(parts[5])
    )


def _state(row: dict, key: str) -> str | None:
    body = row.get(key)
    name = body.get("Name") if isinstance(body, dict) else None
    return name if isinstance(name, str) and name in _STATES else None


def _check(row: dict, key: str) -> str | None:
    body = row.get(key)
    status = body.get("Status") if isinstance(body, dict) else None
    return status if isinstance(status, str) and status in _CHECK_STATES else None


def _diagnose(
    scope: AwsDiagnosticScope,
    instance_ids: Sequence[str] | None = None,
    *,
    _fixture_client_factory: Callable[[str, str], Any] | None = None,
) -> dict:
    """Internal entry point; a synthetic transport can NEVER certify provider access."""
    requested = scope.allowed_instance_ids if instance_ids is None else instance_ids
    if not _valid_ids(requested) or not set(requested).issubset(scope.allowed_instance_ids):
        return _base("denied", "requested_instances_outside_approved_scope", scope)
    requested = list(requested)
    fixture = _fixture_client_factory is not None
    result = _base("unavailable", "provider_read_failed", scope)
    result["requested_instance_ids"] = requested
    result["evidence_class"] = "synthetic_fixture" if fixture else "unverified"
    request_ids = {}
    try:
        factory = _fixture_client_factory or _sdk_client_factory()
        sts = factory("sts", scope.region)
        identity = sts.get_caller_identity()
        identity_id = _request_id(identity)
        if not identity_id:
            result["reason"] = "invalid_identity_receipt"
            return result
        if not _receipt_scope_matches(identity, scope.expected_account):
            result.update(status="denied", reason="aws_account_identity_mismatch")
            return result
        request_ids["sts_get_caller_identity"] = identity_id
        result["identity_matched"] = True
        ec2 = factory("ec2", scope.region)
        described = ec2.describe_instances(InstanceIds=requested)
        describe_id = _request_id(described)
        if not describe_id or described.get("NextToken"):
            result["reason"] = "invalid_or_incomplete_instance_receipt"
            return result
        reservations = described.get("Reservations")
        if not isinstance(reservations, list):
            result["reason"] = "invalid_instance_receipt"
            return result
        records = {}
        for reservation in reservations:
            if not isinstance(reservation, dict) or reservation.get("OwnerId") != scope.expected_account:
                result.update(status="denied", reason="instance_owner_account_mismatch")
                return result
            instances = reservation.get("Instances")
            if not isinstance(instances, list):
                result["reason"] = "invalid_instance_receipt"
                return result
            for row in instances:
                if not isinstance(row, dict):
                    result["reason"] = "invalid_instance_receipt"
                    return result
                iid = row.get("InstanceId")
                # Never return an unexpected resource, even if AWS or an
                # intermediary returned it. Do not call status on that batch.
                if not isinstance(iid, str) or iid not in requested or iid in records:
                    result.update(status="denied", reason="unexpected_instance_in_provider_response")
                    return result
                lifecycle = _state(row, "State")
                if lifecycle is None:
                    result["reason"] = "invalid_instance_state"
                    return result
                records[iid] = {
                    "instance_id": iid,
                    "lifecycle_state": lifecycle,
                    "ec2_status_checks": "unknown" if lifecycle == "running" else "not_running",
                    "system_status": None,
                    "instance_status": None,
                }
        request_ids["ec2_describe_instances"] = describe_id
        result["missing_instance_ids"] = [iid for iid in requested if iid not in records]
        result["instances"] = [records[iid] for iid in requested if iid in records]
        result["provider_request_ids"] = request_ids
        if not records:
            result["reason"] = "approved_instances_not_returned"
            return result
    except Exception as exc:
        result["reason"] = _error_reason(exc)
        if result["reason"] == "provider_permission_denied":
            result["status"] = "denied"
        return result

    # Status reads are a separate capability. A partial outage retains the
    # verified lifecycle, but not an invented EC2 health result.
    try:
        status_response = ec2.describe_instance_status(
            InstanceIds=[iid for iid in requested if iid in records],
            IncludeAllInstances=True,
        )
        status_id = _request_id(status_response)
        statuses = status_response.get("InstanceStatuses") if isinstance(status_response, dict) else None
        if not status_id or not isinstance(statuses, list) or status_response.get("NextToken"):
            result.update(status="partial", reason="invalid_or_incomplete_status_receipt")
            return result
        rows = {}
        for row in statuses:
            iid = row.get("InstanceId") if isinstance(row, dict) else None
            if not isinstance(iid, str) or iid not in records or iid in rows:
                result.update(status="partial", reason="unexpected_status_in_provider_response")
                return result
            rows[iid] = row
        request_ids["ec2_describe_instance_status"] = status_id
        for iid, record in records.items():
            row = rows.get(iid, {})
            if not row:
                continue
            lifecycle = _state(row, "InstanceState")
            if lifecycle != record["lifecycle_state"]:
                # EC2 state can change between the reads; never infer health
                # from status measured against a different lifecycle.
                record["ec2_status_checks"] = "unknown"
                record["state_changed_during_read"] = True
                continue
            system_status = _check(row, "SystemStatus")
            instance_status = _check(row, "InstanceStatus")
            record.update(system_status=system_status, instance_status=instance_status)
            if lifecycle != "running":
                record["ec2_status_checks"] = "not_running"
            elif "impaired" in (system_status, instance_status):
                record["ec2_status_checks"] = "impaired"
            elif system_status == instance_status == "ok":
                record["ec2_status_checks"] = "ok"
            else:
                record["ec2_status_checks"] = "unknown"
    except Exception as exc:
        result.update(status="partial", reason=_error_reason(exc))
        return result

    complete = (
        not result["missing_instance_ids"]
        and all(iid in rows for iid in records)
        and all(r["ec2_status_checks"] != "unknown" for r in records.values())
    )
    diagnostic_status = "ok" if complete else "partial"
    result.update(
        status=diagnostic_status if not fixture else "unverified",
        diagnostic_status=diagnostic_status,
        reason="scoped_ec2_read_complete" if complete else "scoped_ec2_read_incomplete",
        provider_verified=bool(complete and not fixture),
        evidence_class="live_provider_read" if not fixture else "synthetic_fixture",
    )
    return result


def read_aws_diagnostics(instance_ids: Sequence[str] | None = None) -> dict:
    """Production entry point: only an optional subset of operator-approved IDs.

    Account, region and maximum resource scope are never caller-controlled.
    Empty or malformed configuration fails without making an SDK request.
    """
    try:
        scope = AwsDiagnosticScope.from_environment()
    except (TypeError, ValueError, AttributeError):
        return _base("unconfigured", "aws_diagnostic_scope_unconfigured")
    return _diagnose(scope, instance_ids)
