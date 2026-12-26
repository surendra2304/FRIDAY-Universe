"""Bound the HTTP wait even when a dependency delays cancellation.

Cancellation cannot prove a remote write was prevented. Never replay a command
automatically; a late dispatch may already have reached a remote service.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable

logger = logging.getLogger(__name__)
_background: set[asyncio.Task] = set()


class ChatDeadline(TimeoutError):
    pass


class ChatDisconnected(Exception):
    pass


def observe_background(task: asyncio.Task) -> None:
    _background.add(task)
    def done(finished: asyncio.Task) -> None:
        _background.discard(finished)
        if not finished.cancelled():
            try:
                finished.exception()
            except Exception:
                logger.exception("Abandoned chat task failed")
    task.add_done_callback(done)


async def run_bounded(
    operation: Awaitable[Any],
    *,
    timeout: float,
    disconnected: Callable[[], Awaitable[bool]] | None = None,
) -> Any:
    work = asyncio.ensure_future(operation)
    async def monitor() -> None:
        while True:
            if await disconnected():
                return
            await asyncio.sleep(0.2)
    watcher = asyncio.create_task(monitor()) if disconnected else None
    try:
        done, _ = await asyncio.wait(
            {work, watcher} if watcher else {work},
            timeout=timeout, return_when=asyncio.FIRST_COMPLETED,
        )
        if work in done:
            return work.result()
        if watcher in done:
            watcher.result()
            raise ChatDisconnected()
        raise ChatDeadline()
    finally:
        if watcher:
            if not watcher.done():
                watcher.cancel()
            observe_background(watcher)
        if not work.done():
            work.cancel()
            observe_background(work)
