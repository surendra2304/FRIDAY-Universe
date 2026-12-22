"""Read-only, strictly authenticated process-local maintenance receipt."""
from __future__ import annotations

import asyncio
import hmac
import os
from fastapi import APIRouter, HTTPException, Request, Response

from apps.api.dependencies import AGENT_API_KEY_ENV_VARS
from core.maintenance_activity import maintenance_activity

PATH = "/v1/maintenance/quiescence"
router = APIRouter(tags=["Maintenance"])
_RECEIPT_HEADERS = {"Cache-Control": "no-store, private", "Vary": "Authorization, X-Agent-Name, X-API-Key"}


class MaintenanceActivityMiddleware:
    """Count actual ASGI lifetimes including streaming and awaited response tasks."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        scope_type = scope.get("type")
        if scope_type not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        # The receipt itself must not make every observation appear busy.
        # Its route is strictly read-only and has no DB dependency.
        if scope_type == "http" and scope.get("path") == PATH and scope.get("method") == "GET":
            await self.app(scope, receive, send)
            return
        method = scope.get("method", "")
        kind = ("websocket" if scope_type == "websocket" else
                "read" if method in ("GET", "HEAD", "OPTIONS") else "write_capable")
        maintenance_activity.request_started(kind)
        cancelled = False
        try:
            await self.app(scope, receive, send)
        except asyncio.CancelledError:
            cancelled = True
            raise
        finally:
            maintenance_activity.request_finished(kind, cancelled=cancelled)


def _require_direct_reader(request: Request) -> None:
    # Only the existing named FRIDAY/Memora identities may see fleet
    # maintenance metadata. No anonymous-dev bypass, master impersonation
    # or cross-agent delegation for this endpoint.
    agent = request.headers.get("X-Agent-Name", "").strip().lower()
    supplied = request.headers.get("X-API-Key", "").strip()
    authorization = request.headers.get("Authorization", "")
    if not supplied and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    if not agent or not supplied:
        raise HTTPException(401, "Maintenance credentials required", headers=_RECEIPT_HEADERS)
    if agent not in {"friday", "memora"} or request.headers.get("X-On-Behalf-Of"):
        raise HTTPException(403, "Direct maintenance identity required", headers=_RECEIPT_HEADERS)
    expected = os.getenv(AGENT_API_KEY_ENV_VARS[agent], "")
    if not expected:
        raise HTTPException(503, "Maintenance identity unavailable", headers=_RECEIPT_HEADERS)
    if not hmac.compare_digest(expected.encode("utf-8"), supplied.encode("utf-8")):
        raise HTTPException(401, "Maintenance credentials rejected", headers=_RECEIPT_HEADERS)


@router.get(PATH)
async def quiescence_receipt(request: Request, response: Response) -> dict:
    _require_direct_reader(request)
    for name, value in _RECEIPT_HEADERS.items():
        response.headers[name] = value
    return maintenance_activity.snapshot()
