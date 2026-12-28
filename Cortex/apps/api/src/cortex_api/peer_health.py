"""Bounded peer health probes for Cortex readiness.

Peers are optional dependencies: a failed or slow peer is reported DOWN
with evidence, never as a fabricated UNKNOWN, and probes run in parallel
under a hard overall deadline so /ready cannot hang on a peer.
"""
from __future__ import annotations

import asyncio
import os
from typing import Awaitable, Callable

import httpx

PEER_HEALTH_URLS: dict[str, str] = {
    "sentinel": os.getenv("CORTEX_SENTINEL_HEALTH_URL", "http://127.0.0.1:8010/health"),
    "intelx": os.getenv("CORTEX_INTELX_HEALTH_URL", "http://127.0.0.1:8005/health"),
    "futuris": os.getenv("CORTEX_FUTURIS_HEALTH_URL", "http://127.0.0.1:8004/health"),
}

PER_PEER_TIMEOUT_SECONDS = float(os.getenv("CORTEX_PEER_PROBE_TIMEOUT_SECONDS", "1.0"))
OVERALL_TIMEOUT_SECONDS = float(os.getenv("CORTEX_PEER_PROBE_OVERALL_SECONDS", "2.0"))

Fetch = Callable[[str], Awaitable[int]]


async def _fetch_status(url: str) -> int:
    async with httpx.AsyncClient(timeout=PER_PEER_TIMEOUT_SECONDS) as client:
        response = await client.get(url)
        return response.status_code


async def probe_peer(name: str, url: str, fetch: Fetch = _fetch_status) -> str:
    try:
        status = await asyncio.wait_for(fetch(url), timeout=PER_PEER_TIMEOUT_SECONDS)
    except asyncio.TimeoutError:
        return f"DOWN: {name} health probe timed out"
    except Exception as exc:  # peer errors are evidence, not readiness failures
        return f"DOWN: {name} health probe failed ({type(exc).__name__})"
    return "UP" if status == 200 else f"DOWN: {name} health HTTP {status}"


async def probe_peers(
    urls: dict[str, str] | None = None, fetch: Fetch = _fetch_status
) -> dict[str, str]:
    targets = PEER_HEALTH_URLS if urls is None else urls
    names = list(targets)
    try:
        results = await asyncio.wait_for(
            asyncio.gather(*(probe_peer(name, targets[name], fetch) for name in names)),
            timeout=OVERALL_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        return {name: f"DOWN: {name} health probe timed out" for name in names}
    return dict(zip(names, results))
