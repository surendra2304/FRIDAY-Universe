"""Bounded peer health probes for Cortex readiness."""
from __future__ import annotations

import asyncio
import math
import os
import time
from typing import Awaitable, Callable

import httpx


def _bounded_env(name: str, default: float, low: float, high: float) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default
    if not math.isfinite(value):
        return default
    return min(high, max(low, value))


PEER_HEALTH_URLS: dict[str, str] = {
    "sentinel": os.getenv("CORTEX_SENTINEL_HEALTH_URL", "http://127.0.0.1:8008/health"),
    "intelx": os.getenv("CORTEX_INTELX_HEALTH_URL", "https://friday-universe.duckdns.org/intelx/health"),
    "futuris": os.getenv("CORTEX_FUTURIS_HEALTH_URL", "https://friday-universe.duckdns.org/futuris/health"),
    "ai_universe": os.getenv("CORTEX_AI_UNIVERSE_HEALTH_URL", ""),
}

PER_PEER_TIMEOUT_SECONDS = _bounded_env("CORTEX_PEER_PROBE_TIMEOUT_SECONDS", 1.0, 0.1, 5.0)
OVERALL_TIMEOUT_SECONDS = _bounded_env("CORTEX_PEER_PROBE_OVERALL_SECONDS", 2.0, 0.2, 10.0)
# Peer results are cached so /ready does not wait on slow peers (intelx /
# futuris gateway health routinely exceeds the 1.0s per-peer timeout).
# TTL is bounded to 15-30s: fresh enough that a sentinel verdict is never
# presented as current for long, and the payload always carries the
# probe age + stale flag so a cached verdict is never passed off as live.
PEER_CACHE_TTL_SECONDS = _bounded_env("CORTEX_PEER_CACHE_TTL_SECONDS", 20.0, 15.0, 30.0)
# Cold start only: wait at most this long for the first probe so a fast
# local peer (sentinel, ~ms) still reports truthfully on the first
# /ready, while a slow peer cannot push /ready past its 500ms budget.
PEER_CACHE_COLD_WAIT_SECONDS = 0.4
# Autonomous refresh: without it the cache only refreshes when /ready
# is called, so an idle Cortex serves an entry whose age grows without
# bound (stale flag truthful, but the first caller after idle always
# gets the stale verdict). A background task started on first cache
# use re-probes every interval (~TTL/2, env-bounded 5-30s) through
# the same non-reentrant guard, so idle age stays under TTL + probe
# duration. Set the env to 0-equivalent low bound handling in
# PeerResultCache (interval <= 0 disables) for tests.
PEER_CACHE_AUTOREFRESH_SECONDS = _bounded_env(
    "CORTEX_PEER_CACHE_AUTOREFRESH_SECONDS", PEER_CACHE_TTL_SECONDS / 2.0, 5.0, 30.0
)

Fetch = Callable[[str], Awaitable[int]]


async def _fetch_status(url: str) -> int:
    async with httpx.AsyncClient(timeout=PER_PEER_TIMEOUT_SECONDS) as client:
        response = await client.get(url)
        return response.status_code


async def probe_peer(name: str, url: str, fetch: Fetch = _fetch_status) -> str:
    if not url:
        return "UNKNOWN: no live readiness probe configured"
    try:
        status = await asyncio.wait_for(fetch(url), timeout=PER_PEER_TIMEOUT_SECONDS)
        ok = status == 200
    except asyncio.TimeoutError:
        return f"DOWN: {name} health probe timed out"
    except Exception as exc:
        return f"DOWN: {name} health probe failed ({type(exc).__name__})"
    return "UP" if ok else f"DOWN: {name} health HTTP {status}"


async def probe_peers(
    urls: dict[str, str] | None = None,
    fetch: Fetch = _fetch_status,
    *,
    overall_timeout: float | None = None,
) -> dict[str, str]:
    targets = PEER_HEALTH_URLS if urls is None else urls
    if not isinstance(targets, dict):
        return {}
    names = list(targets)
    if not names:
        return {}
    timeout = OVERALL_TIMEOUT_SECONDS if overall_timeout is None else max(0.0, overall_timeout)
    tasks = {name: asyncio.ensure_future(probe_peer(name, targets[name], fetch)) for name in names}
    try:
        done, pending = await asyncio.wait(set(tasks.values()), timeout=timeout)
    except asyncio.CancelledError:
        # Caller deadline fired first: cancel + gather inner peer tasks so
        # none leak past the readiness response, then propagate.
        for task in tasks.values():
            task.cancel()
        await asyncio.gather(*tasks.values(), return_exceptions=True)
        raise
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)
    out: dict[str, str] = {}
    for name, task in tasks.items():
        if task in done:
            try:
                out[name] = task.result()
            except Exception as exc:
                out[name] = f"DOWN: {name} health probe failed ({type(exc).__name__})"
        else:
            out[name] = f"DOWN: {name} health probe timed out"
    return out


Probe = Callable[..., Awaitable[dict[str, str]]]


class PeerResultCache:
    """TTL cache over ``probe_peers`` with a single background refresh.

    ``get`` returns ``(results, age_seconds, stale)``. A fresh entry is
    served as-is. A stale entry is served immediately (age reported,
    ``stale=True``) while exactly one background refresh runs; further
    callers never start a second refresh (non-reentrant guard) and
    never block on it. On a cold cache the caller waits at most
    ``cold_wait`` seconds for the first probe; if it has not landed,
    every peer reports ``UNKNOWN: probe pending`` rather than a
    fabricated UP/DOWN, and the background refresh keeps running.
    A failed refresh keeps the previous entry, so its age keeps
    growing truthfully until a refresh succeeds. Age is stamped at
    probe start, not refresh completion, so a slow probe's duration
    is included in the reported observation age.

    Autonomous refresh: the first ``get`` also starts one background
    task that re-probes every ``autorefresh_seconds`` (~TTL/2)
    through the same non-reentrant guard, so the entry stays fresh
    while Cortex is idle and no /ready caller is needed to trigger
    a refresh. A failed autonomous refresh keeps the stale entry
    (age truthful, stale flag set) and the loop retries next
    interval. ``reset``/``stop_autorefresh`` cancel the task for
    shutdown; ``autorefresh_seconds <= 0`` disables it.
    """

    def __init__(
        self,
        *,
        ttl_seconds: float = PEER_CACHE_TTL_SECONDS,
        cold_wait_seconds: float = PEER_CACHE_COLD_WAIT_SECONDS,
        autorefresh_seconds: float = PEER_CACHE_AUTOREFRESH_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        probe: Probe | None = None,
    ) -> None:
        self._ttl = ttl_seconds
        self._cold_wait = cold_wait_seconds
        self._autorefresh = autorefresh_seconds
        self._clock = clock
        self._probe: Probe = probe_peers if probe is None else probe
        self._key: tuple | None = None
        self._results: dict[str, str] | None = None
        self._fetched_at: float | None = None
        self._refresh_task: asyncio.Task | None = None
        self._autorefresh_task: asyncio.Task | None = None
        self._autorefresh_key: tuple | None = None

    def _start_refresh(self, key: tuple, urls: dict[str, str], fetch: Fetch) -> asyncio.Task:
        if self._refresh_task is not None and not self._refresh_task.done():
            return self._refresh_task
        self._refresh_task = asyncio.ensure_future(self._refresh(key, urls, fetch))
        return self._refresh_task

    def _ensure_autorefresh(self, key: tuple, urls: dict[str, str], fetch: Fetch) -> None:
        if self._autorefresh <= 0:
            return
        if (
            self._autorefresh_task is not None
            and not self._autorefresh_task.done()
            and self._autorefresh_key == key
        ):
            return
        # First use, or targets changed: (re)start the single loop.
        self.stop_autorefresh()
        self._autorefresh_key = key
        self._autorefresh_task = asyncio.ensure_future(
            self._autorefresh_loop(key, urls, fetch)
        )

    async def _autorefresh_loop(self, key: tuple, urls: dict[str, str], fetch: Fetch) -> None:
        while True:
            await asyncio.sleep(self._autorefresh)
            if self._autorefresh_key != key:
                return
            age = (
                None
                if self._fetched_at is None or self._key != key
                else max(0.0, self._clock() - self._fetched_at)
            )
            if age is None or age >= self._autorefresh:
                # Same non-reentrant guard as get(): never two probes.
                self._start_refresh(key, urls, fetch)

    def stop_autorefresh(self) -> None:
        if self._autorefresh_task is not None and not self._autorefresh_task.done():
            self._autorefresh_task.cancel()
        self._autorefresh_task = None
        self._autorefresh_key = None

    async def _refresh(self, key: tuple, urls: dict[str, str], fetch: Fetch) -> None:
        # Stamp at probe start: stamping at completion would understate
        # the observation age by the probe duration (TP11 NEEDS).
        probe_started_at = self._clock()
        try:
            results = await self._probe(urls, fetch)
        except asyncio.CancelledError:
            raise
        except Exception:
            # Keep the previous entry; its age stays truthful and the
            # next stale get() retries the refresh.
            return
        if isinstance(results, dict) and results:
            self._key = key
            self._results = dict(results)
            self._fetched_at = probe_started_at

    async def get(
        self,
        urls: dict[str, str] | None = None,
        fetch: Fetch = _fetch_status,
    ) -> tuple[dict[str, str], float | None, bool]:
        targets = PEER_HEALTH_URLS if urls is None else urls
        if not isinstance(targets, dict) or not targets:
            return {}, None, False
        key = (tuple(sorted(targets.items())), id(fetch))
        self._ensure_autorefresh(key, targets, fetch)
        if self._results is not None and self._key == key and self._fetched_at is not None:
            age = max(0.0, self._clock() - self._fetched_at)
            if age < self._ttl:
                return dict(self._results), age, False
            self._start_refresh(key, targets, fetch)
            return dict(self._results), age, True
        # Cold (or different targets): one background refresh, bounded wait.
        task = self._start_refresh(key, targets, fetch)
        try:
            await asyncio.wait_for(asyncio.shield(task), timeout=self._cold_wait)
        except asyncio.TimeoutError:
            pass
        if self._results is not None and self._key == key and self._fetched_at is not None:
            age = max(0.0, self._clock() - self._fetched_at)
            return dict(self._results), age, age >= self._ttl
        pending = {name: "UNKNOWN: peer probe pending" for name in targets}
        return pending, None, True

    def reset(self) -> None:
        self.stop_autorefresh()
        if self._refresh_task is not None and not self._refresh_task.done():
            self._refresh_task.cancel()
        self._refresh_task = None
        self._key = None
        self._results = None
        self._fetched_at = None


_PEER_CACHE = PeerResultCache()


async def cached_probe_peers(
    urls: dict[str, str] | None = None,
    fetch: Fetch = _fetch_status,
) -> tuple[dict[str, str], float | None, bool]:
    """Cached peer verdicts for /ready: ``(results, age_seconds, stale)``."""
    return await _PEER_CACHE.get(urls, fetch)


def reset_peer_cache() -> None:
    _PEER_CACHE.reset()


def stop_peer_cache_autorefresh() -> None:
    """Cancel the autonomous refresh task (app shutdown hook)."""
    _PEER_CACHE.stop_autorefresh()
