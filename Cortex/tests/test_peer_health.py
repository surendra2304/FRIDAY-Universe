import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "api" / "src"))

from cortex_api.peer_health import probe_peer, probe_peers


def run(coro):
    return asyncio.run(coro)


def test_peer_up_on_200():
    async def fetch(url):
        return 200

    assert run(probe_peer("sentinel", "http://x/health", fetch)) == "UP"


def test_peer_down_on_non_200():
    async def fetch(url):
        return 503

    assert "DOWN" in run(probe_peer("futuris", "http://x/health", fetch))


def test_peer_down_on_error_not_unknown():
    async def fetch(url):
        raise ConnectionError("refused")

    result = run(probe_peer("intelx", "http://x/health", fetch))
    assert result.startswith("DOWN")
    assert "UNKNOWN" not in result


def test_probe_peers_parallel_all_reported():
    async def fetch(url):
        return 200 if "sentinel" in url else 500

    results = run(probe_peers({"sentinel": "http://sentinel/health", "intelx": "http://intelx/health"}, fetch))
    assert results["sentinel"] == "UP"
    assert results["intelx"].startswith("DOWN")


def test_defaults_and_ai_universe():
    from cortex_api.peer_health import PEER_HEALTH_URLS, _bounded_env
    assert ":8008/" in PEER_HEALTH_URLS["sentinel"]
    assert "ai_universe" in PEER_HEALTH_URLS
    assert _bounded_env("NOPE_X", 1.0, 0.1, 5.0) == 1.0


def test_empty_url_unknown():
    assert run(probe_peer("ai_universe", "")) .startswith("UNKNOWN")


def test_probe_peers_empty():
    assert run(probe_peers({})) == {}


def test_probe_peers_cancel_gathered_within_budget():
    import time
    cancelled = []

    async def fetch(url):
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            cancelled.append(url)
            raise
        return 200

    async def main():
        started = time.perf_counter()
        result = await probe_peers(
            {"sentinel": "http://x/health"}, fetch, overall_timeout=0.05
        )
        elapsed = time.perf_counter() - started
        pending = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        return result, elapsed, pending

    result, elapsed, pending = run(main())
    assert result["sentinel"].startswith("DOWN")
    assert elapsed < 1.0
    assert cancelled, "inner peer fetch was not cancelled"
    assert pending == [], f"leaked pending tasks: {pending}"


def test_probe_peers_external_cancel_gathers_inner():
    import time
    cancelled = []

    async def fetch(url):
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            cancelled.append(url)
            raise
        return 200

    async def main():
        task = asyncio.ensure_future(
            probe_peers({"sentinel": "http://x/health"}, fetch, overall_timeout=5.0)
        )
        await asyncio.sleep(0.05)
        started = time.perf_counter()
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        elapsed = time.perf_counter() - started
        pending = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        return elapsed, pending

    elapsed, pending = run(main())
    assert elapsed < 1.0
    assert cancelled, "inner peer fetch was not cancelled on external cancel"
    assert pending == [], f"leaked pending tasks: {pending}"

