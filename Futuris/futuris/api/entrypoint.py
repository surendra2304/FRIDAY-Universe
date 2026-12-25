"""ASGI launch selector: legacy app or a genuinely inert passive process.

Deploy this entrypoint only with an explicitly reviewed role change. Passive
mode is a process-local admission boundary, not a distributed lease, a
quiescence receipt from another process, or automatic authority transfer.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Mapping, Any

_ROLE_KEYS = frozenset({"FUTURIS_BACKGROUND_ROLE", "BACKGROUND_ROLE"})
_ROLES = frozenset({"legacy", "passive"})


def _role_from(values: Mapping[str, Any]) -> str | None:
    declared = [
        value for key, value in values.items()
        if isinstance(key, str) and key.upper() in _ROLE_KEYS
    ]
    if not declared:
        return None
    if any(not isinstance(value, str) or value not in _ROLES for value in declared):
        # Never print a possibly sensitive malformed environment value.
        raise RuntimeError("Unsupported Futuris background role")
    if len(set(declared)) != 1:
        raise RuntimeError("Conflicting Futuris background roles")
    return declared[0]


def select_background_role() -> str:
    # Explicit process environment is authoritative. For unit EnvironmentFile
    # launches this also avoids loading any other dotenv configuration.
    explicit = _role_from(os.environ)
    if explicit is not None:
        return explicit
    # Match the existing local .env configuration convention, but do not
    # interpolate arbitrary values into role authority or initialize Settings.
    path = Path(".env")
    if path.exists():
        from dotenv import dotenv_values
        local_role = _role_from(dotenv_values(path, interpolate=False))
        if local_role is not None:
            return local_role
    return "legacy"


class InertPassiveApp:
    """Respond only with a fixed local role receipt; no business app is loaded."""

    async def __call__(self, scope, receive, send) -> None:
        kind = scope["type"]
        if kind == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
                else:
                    raise RuntimeError("Unexpected passive lifecycle message")
        if kind == "http":
            from starlette.responses import JSONResponse
            if scope.get("method") == "GET" and scope.get("path") == "/_background-role":
                response = JSONResponse({
                    "role": "passive",
                    "authority": False,
                    "storage_read_only": False,
                    "storage_initialized": False,
                    "providers_initialized": False,
                    "background_tasks_started": False,
                })
            else:
                response = JSONResponse({"error": "passive_background_role"}, status_code=503)
            await response(scope, receive, send)
            return
        if kind == "websocket":
            await send({"type": "websocket.close", "code": 1013})
            return
        raise RuntimeError("Unsupported passive ASGI scope")


def build_application():
    role = select_background_role()
    if role == "passive":
        # Deliberately never import futuris.api.app, infrastructure Settings,
        # ORM/storage, provider adapters, scheduler or event consumer here.
        return InertPassiveApp()
    # Same app object and native lifecycle as the pre-existing default.
    from futuris.api.app import app as legacy_app
    return legacy_app


app = build_application()
