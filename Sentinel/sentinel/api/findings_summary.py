"""Bounded authenticated count of existing open findings; never assess or hydrate findings."""
from __future__ import annotations

import asyncio
import hmac
import os
import time
from weakref import WeakSet
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request

from sentinel.config.settings import get_settings
from sentinel.storage.repositories.factory import get_finding_repository
from sentinel.storage.repositories.in_memory import InMemoryFindingRepository
from sentinel.storage.repositories.oracle import OracleFindingRepository

router = APIRouter()
_READ_TIMEOUT_SECONDS = 5.0
_READ_MAX_AGE_SECONDS = 15.0
_pending: asyncio.Task | None = None
_pending_started = 0.0
_detached: asyncio.Task | None = None
_abandoned: WeakSet[asyncio.Task] = WeakSet()


def require_findings_summary_auth(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> None:
    """Require the existing Sentinel service credential even in dev auth mode."""
    settings = get_settings()
    expected = (os.getenv("SENTINEL_API_KEY") or settings.api_key.get_secret_value()).strip()
    if len(expected) < 32 or expected.lower() in {
        "sentinel_api", "change-me", "changeme", "password", "secret",
    }:
        raise HTTPException(status_code=503, detail="Stored findings access is not configured.")
    supplied = (x_api_key or "").strip()
    if not supplied and authorization and authorization.lower().startswith("bearer "):
        supplied = authorization[7:].strip()
    if not supplied:
        raise HTTPException(status_code=401, detail="A Sentinel API key is required.")
    if not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
        raise HTTPException(status_code=403, detail="The Sentinel API key is invalid.")


def _unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail="Stored findings count could not be read.")


async def _read_count() -> dict:
    settings = get_settings()
    source = settings.storage_backend_normalized
    repo = get_finding_repository()
    if not ((source == "oracle" and isinstance(repo, OracleFindingRepository)) or
            (source == "memory" and isinstance(repo, InMemoryFindingRepository))):
        raise _unavailable()
    count = await repo.count_open_findings()
    if type(count) is not int or count < 0:
        raise _unavailable()
    return {
        "status": "open", "source": source, "assessment_run": False,
        "count": count, "task_id": None, "severity": None,
        "observed_at": datetime.now(timezone.utc).isoformat(),
    }


def _finished(task: asyncio.Task) -> None:
    global _pending, _pending_started, _detached
    if _pending is task:
        _pending = None
        _pending_started = 0.0
    if _detached is task:
        _detached = None
    if not task.cancelled():
        task.exception()


@router.get("/findings/summary", tags=["Findings & Evidence"])
async def findings_summary(
    request: Request,
    status: Literal["open"] = Query("open"),
    _: None = Depends(require_findings_summary_auth),
) -> dict:
    """Count stored open findings only, without starting an assessment."""
    global _pending, _pending_started, _detached
    # Do not silently ignore a selector or return an unrequested aggregate.
    pairs = request.query_params.multi_items()
    if len(pairs) > 1 or any(key != "status" for key, _ in pairs):
        raise HTTPException(status_code=422, detail="Only status=open is supported.")
    if _detached is not None and _detached.done():
        _detached = None
    if _pending is not None and not _pending.done():
        if _pending.get_loop() is not asyncio.get_running_loop():
            raise _unavailable()
        stale = (_READ_MAX_AGE_SECONDS > 0 and
                 time.monotonic() - _pending_started >= _READ_MAX_AGE_SECONDS)
        if not stale or _detached is not None:
            raise _unavailable()
        # Keep the old task and its session alive, but its receipt can never
        # satisfy another caller. Permit exactly one bounded replacement.
        _abandoned.add(_pending)
        _detached = _pending
        _pending = None
        _pending_started = 0.0
    task = asyncio.create_task(_read_count())
    _pending = task
    _pending_started = time.monotonic()
    started = _pending_started
    task.add_done_callback(_finished)
    # Timeout/caller disconnect must not cancel a driver-owned Oracle checkout.
    done, _ = await asyncio.wait({task}, timeout=_READ_TIMEOUT_SECONDS)
    if (not done or task in _abandoned
            or (_READ_MAX_AGE_SECONDS > 0
                and time.monotonic() - started >= _READ_MAX_AGE_SECONDS)):
        raise _unavailable()
    try:
        return task.result()
    except Exception:
        # A repository exception, even HTTPException, may carry raw storage
        # details. Expose only the fixed stored-count-unavailable receipt.
        raise _unavailable() from None
