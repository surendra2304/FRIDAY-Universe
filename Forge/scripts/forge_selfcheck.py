#!/usr/bin/env python3
"""TASK-P22-562: Forge deep self-check (self-upgrade slice 1).

The shallow fleet live_probe answers "does Forge reply"; this check
answers "is Forge's event loop healthy". It samples /health latency,
reads /status (including the loop-lag sampler fields shipped with this
slice), and judges both against explicit budgets:

- health latency: p95 < 1000 ms and max < 5000 ms over N samples
  (a wedged loop shows up here first — FRG-039 recorded /health 000
  during a wedge);
- loop lag (post-deploy): sampler running, p95 < 100 ms, zero wedge
  events (>250 ms drift) in the window. Pre-deploy builds report the
  fields absent and the verdict says so honestly instead of passing.

Stdlib only. Exit codes: 0 healthy, 1 budget breach, 2 unreachable.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request

HEALTH_P95_BUDGET_MS = 1000.0
HEALTH_MAX_BUDGET_MS = 5000.0
LAG_P95_BUDGET_MS = 100.0


def percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(pct * len(ordered)))
    return ordered[index]


def judge(health_ms: list[float], status: dict | None) -> dict:
    """Pure verdict over sampled latencies + a /status payload."""
    checks: dict[str, dict] = {}
    p95 = percentile(health_ms, 0.95)
    peak = max(health_ms) if health_ms else None
    checks["health_latency"] = {
        "samples": len(health_ms),
        "p50_ms": round(percentile(health_ms, 0.50), 3) if health_ms else None,
        "p95_ms": round(p95, 3) if p95 is not None else None,
        "max_ms": round(peak, 3) if peak is not None else None,
        "pass": bool(health_ms)
        and p95 is not None
        and p95 < HEALTH_P95_BUDGET_MS
        and peak is not None
        and peak < HEALTH_MAX_BUDGET_MS,
    }
    event_loop = (status or {}).get("event_loop")
    if not isinstance(event_loop, dict) or not event_loop:
        checks["event_loop"] = {
            "present": False,
            "pass": False,
            "note": "loop-lag fields absent (pre-deploy build or sampler not started)",
        }
    else:
        lag_p95 = event_loop.get("p95_ms")
        checks["event_loop"] = {
            "present": True,
            "sampler_running": bool(event_loop.get("sampler_running")),
            "p95_ms": lag_p95,
            "max_ms": event_loop.get("max_ms"),
            "wedge_events": event_loop.get("wedge_events"),
            "pass": bool(event_loop.get("sampler_running"))
            and lag_p95 is not None
            and lag_p95 < LAG_P95_BUDGET_MS
            and (event_loop.get("wedge_events") or 0) == 0,
        }
    healthy = all(check["pass"] for check in checks.values())
    return {"healthy": healthy, "checks": checks}


def _get_json(url: str, timeout: float) -> tuple[dict | None, float]:
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8", "replace"))
        return payload, (time.monotonic() - start) * 1000.0
    except Exception:
        return None, (time.monotonic() - start) * 1000.0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Forge deep self-check")
    parser.add_argument("--base", default="http://127.0.0.1:8006")
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--interval", type=float, default=0.3)
    args = parser.parse_args(argv)
    base = args.base.rstrip("/")
    latencies: list[float] = []
    reachable = False
    for _ in range(max(1, args.samples)):
        payload, elapsed = _get_json(f"{base}/health", args.timeout)
        if payload is not None:
            reachable = True
            latencies.append(elapsed)
        time.sleep(args.interval)
    if not reachable:
        print(json.dumps({"healthy": False, "error": "forge unreachable"}))
        return 2
    status, _ = _get_json(f"{base}/status", args.timeout)
    verdict = judge(latencies, status)
    verdict["base"] = base
    verdict["forge_status"] = (status or {}).get("status")
    print(json.dumps(verdict, indent=2))
    return 0 if verdict["healthy"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
