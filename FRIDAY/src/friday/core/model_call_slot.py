"""One non-queueing model slot; cancelling a waiter never releases running work."""
from __future__ import annotations

import asyncio
from concurrent.futures import Future, ThreadPoolExecutor
from threading import Lock
from typing import Any, Callable


class ModelBusy(RuntimeError):
    """A preceding model call has not completed; do not queue or retry it."""


class SingleModelCall:
    def __init__(self, label: str):
        self._lock = Lock()
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix=label)
        self._running: Future | None = None

    def _finished(self, future: Future) -> None:
        with self._lock:
            if self._running is future:
                self._running = None

    async def call(self, fn: Callable[..., Any], *args, timeout: float, **kwargs) -> Any:
        with self._lock:
            if self._running is not None and not self._running.done():
                raise ModelBusy("model call still running")
            future = self._executor.submit(fn, *args, **kwargs)
            self._running = future
        future.add_done_callback(self._finished)
        wrapped = asyncio.wrap_future(future)
        # Observe a late exception without ever handing a prior result to a
        # different user/request. Cancelling the waiter must not free a live slot.
        def observe(item):
            if not item.cancelled():
                item.exception()
        wrapped.add_done_callback(observe)
        done, _ = await asyncio.wait({wrapped}, timeout=timeout)
        if wrapped not in done:
            raise asyncio.TimeoutError
        return wrapped.result()
