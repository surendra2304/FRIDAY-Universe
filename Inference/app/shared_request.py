"""Cancel unused shared request without cancelling another caller (UTP-162).

Gap this closes: cancelling one caller of a shared/deduped model
request could cancel the provider call for everyone, or a cancelled
result could be cached as success.

Here a SharedRequest tracks interested callers. Cancelling one
caller only removes that caller; the provider invocation continues
for remaining callers and only they receive the result. Cancelling
the last caller cancels the request: one cancellation, zero late
results, nothing cached; a retry starts a clean provider call.
"""

from __future__ import annotations


class SharedRequest:
    def __init__(self, provider):
        self._provider = provider
        self._callers = set()
        self._cancelled = False
        self._result = None
        self.provider_invocations = 0
        self.cancellations = 0

    def _valid(self, caller):
        if not isinstance(caller, str) or not caller.strip() or caller != caller.strip():
            return None
        try:
            caller.encode('utf-8')
        except UnicodeEncodeError:
            return None
        return caller

    def join(self, caller: str):
        c = self._valid(caller)
        if c is not None and not self._cancelled and self._result is None:
            self._callers.add(c)

    def cancel(self, caller: str) -> dict:
        c = self._valid(caller)
        if c is not None and c in self._callers:
            self._callers.discard(c)
            if not self._callers and self._result is None and not self._cancelled:
                self._cancelled = True
                self.cancellations += 1
        return {"cancelled_caller": caller,
                "remaining": sorted(self._callers),
                "request_cancelled": self._cancelled}

    def complete(self) -> dict:
        if self._result is not None:
            return {"status": "completed",
                    "delivered_to": sorted(self._callers),
                    "result": self._result, "cached": True}
        if self._cancelled:
            return {"status": "cancelled", "delivered_to": [],
                    "cached": False}
        self.provider_invocations += 1
        self._result = self._provider()
        return {"status": "completed",
                "delivered_to": sorted(self._callers),
                "result": self._result, "cached": True}


class SharedRequestPool:
    def __init__(self, provider):
        self._provider = provider
        self._current = None
        self._cache = {}

    def new_attempt(self) -> SharedRequest:
        self._current = SharedRequest(self._provider)
        return self._current

    def finish(self, key: str) -> dict:
        outcome = self._current.complete()
        if outcome["status"] == "completed":
            self._cache[key] = outcome["result"]
        return outcome

    def cached(self, key: str):
        return self._cache.get(key)
