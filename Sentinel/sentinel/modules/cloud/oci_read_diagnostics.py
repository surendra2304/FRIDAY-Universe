"""Scoped OCI GetInstance diagnostics, ported from reviewed 38ea0a3.
No fallback config/API-key, provider mutation, tenancy enumeration, or host commands.
"""
from __future__ import annotations

import os
import re
from datetime import datetime, timezone
from typing import Any, Callable

_OCI_MAX_INSTANCES = 10
_OCI_OCID_RE = re.compile(r"^ocid1\.instance\.[A-Za-z0-9._-]+$")
_OCI_REGION_RE = re.compile(r"^[a-z][a-z0-9-]*-[0-9]+$")


def _oci_observed_at() -> str:
    return datetime.now(timezone.utc).isoformat()


def _oci_failure(status: str, reason: str) -> dict:
    # Do not leak OCI exception messages, service URLs, credentials, or IMDS.
    return {
        "status": status,
        "authentication": "UNVERIFIED",
        "evidence_class": "oci_provider_read_unverified",
        "reason": reason,
        "observed_at": _oci_observed_at(),
    }


def _oci_config() -> tuple[str, tuple[str, ...]] | None:
    """Operator-side, exact-instance scope; caller parameters cannot expand it."""
    region = os.getenv("OCI_MCP_REGION", "").strip()
    raw = os.getenv("OCI_MCP_ALLOWED_INSTANCE_IDS", "")
    ids = tuple(item.strip() for item in raw.split(","))
    if (
        not _OCI_REGION_RE.fullmatch(region)
        or not ids
        or len(ids) > _OCI_MAX_INSTANCES
        or len(set(ids)) != len(ids)
        or any(len(item) > 255 or not _OCI_OCID_RE.fullmatch(item) for item in ids)
    ):
        return None
    return region, ids


def _oci_error(exc: Exception) -> dict:
    # OCI's 404 can deliberately conflate not-found and permission denial.
    if getattr(exc, "status", None) in (401, 403, 404):
        return _oci_failure("access_denied_or_not_found", "OCI did not authorize or resolve the approved resource.")
    return _oci_failure("unavailable", "OCI provider read failed.")


def _oci_client(region: str) -> Any:
    """Instance principal only; no API-key/config-file fallback or mutating client calls."""
    import oci

    retry = oci.retry.NoneRetryStrategy()
    signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner(
        federation_client_retry_strategy=retry,
    )
    return oci.core.ComputeClient(
        {"region": region},
        signer=signer,
        timeout=(3, 6),
        retry_strategy=retry,
    )


def _oci_get_instance(client: Any, instance_id: str, region: str) -> dict:
    """Use only GetInstance and emit an explicit subset of response fields."""
    try:
        response = client.get_instance(instance_id)
        if getattr(response, "status", None) != 200:
            if getattr(response, "status", None) in (401, 403, 404):
                return _oci_failure("access_denied_or_not_found", "OCI did not authorize or resolve the approved resource.")
            return _oci_failure("unavailable", "No successful OCI GetInstance response.")
        data = response.data
        lifecycle = getattr(data, "lifecycle_state", None)
        if getattr(data, "id", None) != instance_id or lifecycle not in {
            "PROVISIONING", "RUNNING", "STARTING", "STOPPING", "STOPPED",
            "CREATING_IMAGE", "MOVING", "TERMINATING", "TERMINATED",
        }:
            return _oci_failure("unavailable", "OCI response did not resolve the exact instance and lifecycle state.")
        return {
            "status": "verified",
            "authentication": "VERIFIED_SCOPED_READ",
            "evidence_class": "oci_get_instance",
            "observed_at": _oci_observed_at(),
            "instance_id": instance_id,
            "lifecycleState": lifecycle,
            "region": region,
        }
    except Exception as exc:
        return _oci_error(exc)



def _diagnose_oci(instance_id: str, *, _fixture_client_factory: Callable[[str], Any] | None = None) -> dict:
    config = _oci_config()
    if config is None:
        return _oci_failure("not_configured", "Configure approved OCI scope.")
    region, ids = config
    if not isinstance(instance_id, str) or instance_id not in ids:
        return _oci_failure("invalid_scope", "Provide an exact approved instance ID.")
    try:
        client = (_fixture_client_factory or _oci_client)(region)
    except ImportError:
        return _oci_failure("not_configured", "OCI SDK is not installed.")
    except Exception as exc:
        return _oci_error(exc)
    result = _oci_get_instance(client, instance_id, region)
    if _fixture_client_factory is not None:
        result["evidence_class"] = "synthetic_fixture"
        result["authentication"] = "UNVERIFIED"
        if result["status"] == "verified":
            result["status"] = "unverified"
    return result


def read_oci_diagnostics(instance_id: str) -> dict:
    return _diagnose_oci(instance_id)
