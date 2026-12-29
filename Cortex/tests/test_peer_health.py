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



def test_peer_cache_ttl_bounded_15_30():
    from cortex_api.peer_health import PEER_CACHE_TTL_SECONDS, _bounded_env

    assert 15.0 <= PEER_CACHE_TTL_SECONDS <= 30.0
    assert _bounded_env("NOPE_X", 20.0, 15.0, 30.0) == 20.0


def test_peer_cache_fresh_serves_without_refetch_sentinel_truthful():
    from cortex_api.peer_health import PeerResultCache

    calls = []
    now = [1000.0]

    async def fetch(url):
        calls.append(url)
        return 200

    cache = PeerResultCache(ttl_seconds=20.0, clock=lambda: now[0])
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        first = await cache.get(urls, fetch)
        now[0] += 5.0
        second = await cache.get(urls, fetch)
        return first, second

    (r1, age1, stale1), (r2, age2, stale2) = run(main())
    assert r1["sentinel"] == "UP" and stale1 is False and age1 == 0.0
    assert r2["sentinel"] == "UP" and stale2 is False and age2 == 5.0
    assert len(calls) == 1, "fresh cache must not refetch"


def test_peer_cache_stale_age_truthful_background_refresh_flips_sentinel():
    from cortex_api.peer_health import PeerResultCache

    status = [200]
    now = [1000.0]

    async def fetch(url):
        return status[0]

    cache = PeerResultCache(ttl_seconds=20.0, clock=lambda: now[0])
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        first = await cache.get(urls, fetch)
        status[0] = 503
        now[0] += 25.0
        stale = await cache.get(urls, fetch)
        await asyncio.sleep(0.05)  # background refresh lands
        refreshed = await cache.get(urls, fetch)
        return first, stale, refreshed

    (r1, _, _), (r2, age2, stale2), (r3, age3, stale3) = run(main())
    assert r1["sentinel"] == "UP"
    # Stale verdict served immediately but labelled stale with true age.
    assert r2["sentinel"] == "UP" and stale2 is True and age2 == 25.0
    # After refresh the sentinel verdict flips truthfully, age resets.
    assert r3["sentinel"].startswith("DOWN") and stale3 is False and age3 == 0.0


def test_peer_cache_non_reentrant_single_refresh():
    from cortex_api.peer_health import PeerResultCache

    calls = []
    now = [1000.0]
    gate = asyncio.Event()

    async def fetch(url):
        calls.append(url)
        if len(calls) > 1:
            await gate.wait()
        return 200

    cache = PeerResultCache(ttl_seconds=20.0, clock=lambda: now[0])
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        await cache.get(urls, fetch)
        now[0] += 30.0
        results = await asyncio.gather(*(cache.get(urls, fetch) for _ in range(5)))
        gate.set()
        await asyncio.sleep(0.05)
        return results

    results = run(main())
    assert all(stale is True for _, _, stale in results)
    assert len(calls) == 2, f"expected 1 cold + 1 refresh fetch, got {len(calls)}"


def test_peer_cache_cold_slow_unknown_pending_within_budget_then_up():
    import time

    from cortex_api.peer_health import PeerResultCache

    async def fetch(url):
        await asyncio.sleep(0.8)
        return 200

    cache = PeerResultCache(ttl_seconds=20.0, cold_wait_seconds=0.4)
    urls = {"sentinel": "http://sentinel/health", "intelx": "http://intelx/health"}

    async def main():
        started = time.perf_counter()
        cold = await cache.get(urls, fetch)
        elapsed = time.perf_counter() - started
        await asyncio.sleep(0.6)  # background refresh lands
        warm = await cache.get(urls, fetch)
        return cold, elapsed, warm

    (r1, age1, stale1), elapsed, (r2, age2, stale2) = run(main())
    assert elapsed < 0.5, f"cold get blocked {elapsed:.3f}s"
    assert r1["sentinel"].startswith("UNKNOWN") and age1 is None and stale1 is True
    assert r2["sentinel"] == "UP" and stale2 is False and age2 is not None


def test_peer_cache_refresh_failure_keeps_stale_age_growing():
    from cortex_api.peer_health import PeerResultCache

    now = [1000.0]
    fail = [False]

    async def probe(urls, fetch):
        if fail[0]:
            raise RuntimeError("boom")
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(ttl_seconds=20.0, clock=lambda: now[0], probe=probe)
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        await cache.get(urls, fetch)
        fail[0] = True
        now[0] += 25.0
        first_stale = await cache.get(urls, fetch)
        await asyncio.sleep(0.05)
        now[0] += 10.0
        second_stale = await cache.get(urls, fetch)
        await asyncio.sleep(0.05)
        return first_stale, second_stale

    (r1, age1, stale1), (r2, age2, stale2) = run(main())
    assert r1["sentinel"] == "UP" and stale1 is True and age1 == 25.0
    assert r2["sentinel"] == "UP" and stale2 is True and age2 == 35.0


def test_peer_cache_slow_probe_age_includes_probe_duration():
    # TP11 regression: age is stamped at probe start, so a probe that
    # takes 3s reports age >= 3s on landing, not 0s.
    from cortex_api.peer_health import PeerResultCache

    now = [1000.0]
    calls = []

    async def probe(urls, fetch):
        calls.append(urls)
        now[0] += 3.0  # slow probe: clock advances during the probe
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(ttl_seconds=20.0, clock=lambda: now[0], probe=probe)
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        first = await cache.get(urls, fetch)
        now[0] += 5.0
        second = await cache.get(urls, fetch)
        return first, second

    (r1, age1, stale1), (r2, age2, stale2) = run(main())
    assert r1["sentinel"] == "UP" and stale1 is False
    assert age1 is not None and age1 >= 3.0, f"slow-probe age understated: {age1}"
    # Within TTL of the probe-start stamp: served fresh, no refetch,
    # age keeps counting from probe start (3s probe + 5s wait).
    assert r2["sentinel"] == "UP" and stale2 is False
    assert age2 is not None and age2 >= 8.0, f"age must count from probe start: {age2}"
    assert len(calls) == 1, "fresh entry must not refetch"


def test_peer_cache_autorefresh_without_ready_call():
    # Idle Cortex: after the first get(), the background loop must
    # re-probe on its own so age does not grow unbounded.
    from cortex_api.peer_health import PeerResultCache

    calls = []

    async def probe(urls, fetch):
        calls.append(1)
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(
        ttl_seconds=0.05, autorefresh_seconds=0.02, probe=probe
    )
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        first = await cache.get(urls, fetch)
        await asyncio.sleep(0.16)  # no further get() calls
        calls_idle = len(calls)
        second = await cache.get(urls, fetch)
        cache.reset()
        return first, calls_idle, second

    (r1, age1, stale1), calls_idle, (r2, age2, stale2) = run(main())
    assert r1["sentinel"] == "UP" and stale1 is False
    assert calls_idle >= 3, f"autorefresh did not run idle: {calls_idle} probes"
    assert r2["sentinel"] == "UP" and stale2 is False
    assert age2 is not None and age2 < 0.05, f"idle age unbounded: {age2}"


def test_peer_cache_autorefresh_non_reentrant_and_stop():
    from cortex_api.peer_health import PeerResultCache

    calls = []
    release = asyncio.Event()

    async def probe(urls, fetch):
        calls.append(1)
        await release.wait()
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(
        ttl_seconds=0.05, cold_wait_seconds=0.01,
        autorefresh_seconds=0.02, probe=probe,
    )
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        cold = await cache.get(urls, fetch)
        await asyncio.sleep(0.09)  # several intervals, probe still hung
        hung_calls = len(calls)
        cache.stop_autorefresh()
        release.set()
        await asyncio.sleep(0.05)
        stopped_calls = len(calls)
        cache.reset()
        return cold, hung_calls, stopped_calls

    (r, age, stale), hung_calls, stopped_calls = run(main())
    # Cold start still reports UNKNOWN pending, never fabricated DOWN.
    assert r["sentinel"] == "UNKNOWN: peer probe pending"
    assert age is None and stale is True
    assert hung_calls == 1, f"guard breached, {hung_calls} concurrent probes"
    assert stopped_calls == 1, "stop_autorefresh did not cancel the loop"


def test_peer_cache_autorefresh_failure_keeps_stale_entry():
    from cortex_api.peer_health import PeerResultCache

    now = [1000.0]
    fail = [False]

    async def probe(urls, fetch):
        if fail[0]:
            raise RuntimeError("boom")
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(
        ttl_seconds=20.0, autorefresh_seconds=0.02,
        clock=lambda: now[0], probe=probe,
    )
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        await cache.get(urls, fetch)
        fail[0] = True
        now[0] += 25.0
        await asyncio.sleep(0.07)  # autonomous attempts fail
        result = await cache.get(urls, fetch)
        await asyncio.sleep(0.03)
        cache.reset()
        return result

    r, age, stale = run(main())
    assert r["sentinel"] == "UP", "failed refresh must keep previous entry"
    assert stale is True and age == 25.0, f"age must stay truthful: {age}"


def test_peer_cache_autorefresh_disabled():
    from cortex_api.peer_health import PeerResultCache

    calls = []

    async def probe(urls, fetch):
        calls.append(1)
        return {"sentinel": "UP"}

    async def fetch(url):
        return 200

    cache = PeerResultCache(
        ttl_seconds=0.05, autorefresh_seconds=0, probe=probe
    )
    urls = {"sentinel": "http://sentinel/health"}

    async def main():
        await cache.get(urls, fetch)
        await asyncio.sleep(0.09)
        cache.reset()
        return len(calls)

    assert run(main()) == 1, "disabled autorefresh must not probe idle"
