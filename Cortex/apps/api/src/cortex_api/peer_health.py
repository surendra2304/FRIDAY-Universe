"""Bounded peer health probes for Cortex readiness."""
from __future__ import annotations

import asyncio
import math
import os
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
