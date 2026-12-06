#!/usr/bin/env python3
"""TASK-REL-158 — Bridge/gateway health watchdog: fast outage detection + alert.

The fleet health watcher (scripts/fleet_health_watcher.py) probes services
locally on each server every 5 minutes. It cannot see the two endpoints the
whole fleet depends on from the outside:

  * the public gateway ingress  GET https://friday-universe.duckdns.org/health
  * the engineering bridge      GET https://friday-universe.duckdns.org/bridge/health
    (public liveness route; MCP itself lives at /bridge/mcp)
  * the bridge MCP route         POST https://friday-universe.duckdns.org/bridge/mcp
    (JSON-RPC initialize + tools/list; the health route can be 200 while
    MCP is wedged — MCP calls were already failing ~3 min before the
    2026-11-29 outage showed on the health routes)

On 2026-11-29 the bridge was unreachable for 6 consecutive watch runs and
again ~16:52-17:08 IST, and both times workers noticed before any monitor
did. This watchdog closes that gap: it probes three endpoints on a short
cadence (60 s timer), raises a visible alert within minutes of an outage
starting, and records the detection latency as evidence.

Alerting contract (mirrors fleet_health_watcher.py):
    * Every state change is written to the log and the state file (auditable).
    * An alert fires only after --fail-threshold consecutive failed probes of
      the same endpoint (default 2), so one transient blip never pages.
    * --alert-command is invoked once per NEW alert (and once on recovery)
      with env vars FLEET_ALERT_TEXT and FLEET_ALERT_JSON.
    * The state file records first_failure_at and alerted_at per endpoint, so
      detection latency (alerted_at - outage start bound) is measurable.
    * The watchdog NEVER crashes the cycle because one probe failed;
      failures are data, not crashes.

Usage:
    python scripts/bridge_gateway_watchdog.py --once
    python scripts/bridge_gateway_watchdog.py --interval 60
    python scripts/bridge_gateway_watchdog.py --status   # exit 0 fresh+healthy
    python scripts/bridge_gateway_watchdog.py --once \
        --endpoint gateway=https://example.invalid/health \
        --state /tmp/wd.json --alert-command 'echo "$FLEET_ALERT_TEXT"'

Exit codes (--once): 0 = all endpoints healthy, 1 = at least one endpoint
alerting (down past threshold), 2 = degraded (failing but below threshold).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

MCP_URL_DEFAULT = "https://friday-universe.duckdns.org/bridge/mcp"
MCP_PROTOCOL_VERSION = "2025-06-18"
MCP_CLIENT_NAME = "bridge-gateway-watchdog"
MCP_CLIENT_VERSION = "2.0.0"


DEFAULT_ENDPOINTS = [
    ("gateway", "https://friday-universe.duckdns.org/health"),
    ("bridge", "https://friday-universe.duckdns.org/bridge/health"),
    ("mcp", MCP_URL_DEFAULT),
]
STATE_DEFAULT = "/var/lib/friday-universe/bridge-gateway-watchdog-state.json"
PROBE_TIMEOUT_S = 10.0
FAIL_THRESHOLD_DEFAULT = 2

_IST = dt.timezone(dt.timedelta(hours=5, minutes=30), "IST")


def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso(ts: dt.datetime) -> str:
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


def ist_str(ts: dt.datetime) -> str:
    return ts.astimezone(_IST).strftime("%Y-%m-%d %H:%M:%S IST")


@dataclass
class ProbeResult:
    name: str
    url: str
    ok: bool
    http_status: int | None
    latency_ms: float | None
    detail: str = ""
    error: str = ""
    observed_at: str = field(default_factory=lambda: iso(utcnow()))


def probe(name: str, url: str, timeout: float = PROBE_TIMEOUT_S) -> ProbeResult:
    """One GET probe. A 200 whose JSON body self-reports unhealthy fails."""
    start = time.monotonic()
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "friday-bridge-gateway-watchdog/1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(2000).decode("utf-8", "replace")
            latency = (time.monotonic() - start) * 1000
            ok, detail = _judge_body(resp.status, body)
            return ProbeResult(name, url, ok, resp.status, round(latency, 1), detail)
    except urllib.error.HTTPError as exc:
        latency = (time.monotonic() - start) * 1000
        return ProbeResult(name, url, False, exc.code, round(latency, 1),
                           error=f"HTTP {exc.code}")
    except Exception as exc:  # noqa: BLE001 — a probe must never crash the cycle
        latency = (time.monotonic() - start) * 1000
        return ProbeResult(name, url, False, None, round(latency, 1),
                           error=f"{type(exc).__name__}: {exc}"[:200])


def _judge_body(status: int, body: str) -> tuple[bool, str]:
    if status != 200:
        return False, f"HTTP {status}"
    try:
        data = json.loads(body)
    except (ValueError, TypeError):
        return True, "200 (non-JSON body)"
    if isinstance(data, dict):
        for key in ("status", "overall"):
            val = str(data.get(key, "")).lower()
            if val in ("unhealthy", "down", "error", "failed"):
                return False, f"200 but {key}={val}"
        return True, f"200 status={data.get('status', data.get('overall', 'ok'))}"
    return True, "200"


def _read_sse_json(payload: bytes) -> dict | None:
    """First JSON-RPC result/error object from an SSE (or plain JSON) body."""
    text = payload.decode("utf-8", errors="replace")
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            line = line[5:].strip()
        elif not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except (ValueError, TypeError):
            continue
        if isinstance(obj, dict) and ("result" in obj or "error" in obj):
            return obj
    return None


def _mcp_headers(session: str | None = None) -> dict[str, str]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": MCP_PROTOCOL_VERSION,
    }
    if session:
        headers["Mcp-Session-Id"] = session
    return headers


def _mcp_call(url: str, payload: dict, timeout: float,
              session: str | None = None) -> tuple[dict | None, str | None]:
    """One MCP JSON-RPC POST. Returns (parsed result/error object, session id)."""
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers=_mcp_headers(session))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return _read_sse_json(resp.read()), resp.headers.get("Mcp-Session-Id")


def probe_mcp(name: str, url: str, timeout: float = PROBE_TIMEOUT_S) -> ProbeResult:
    """One MCP probe: initialize + tools/list. No credential: the public
    bridge MCP route answers initialize unauthenticated (verified 2026-11-30
    from Server 1: HTTP 200, session id issued, protocol 2025-06-18)."""
    start = time.monotonic()

    def fail(http_status: int | None, error: str) -> ProbeResult:
        latency = (time.monotonic() - start) * 1000
        return ProbeResult(name, url, False, http_status, round(latency, 1),
                           error=error[:200])

    try:
        init, session = _mcp_call(url, {
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": MCP_PROTOCOL_VERSION,
                       "capabilities": {},
                       "clientInfo": {"name": MCP_CLIENT_NAME,
                                      "version": MCP_CLIENT_VERSION}},
        }, timeout)
        if init is None or "result" not in init:
            return fail(None, "MCP initialize: no result")
        if not session:
            return fail(None, "MCP initialize: no session id")
        server = (init.get("result") or {}).get("serverInfo", {}) or {}
        try:
            _mcp_call(url, {"jsonrpc": "2.0",
                            "method": "notifications/initialized"},
                      timeout, session)
        except Exception:  # noqa: BLE001 — notification is best-effort
            pass
        listed, _ = _mcp_call(url, {
            "jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {},
        }, timeout, session)
        if listed is None or "result" not in listed:
            return fail(None, "MCP tools/list: no result")
        tools = (listed.get("result") or {}).get("tools", []) or []
        latency = (time.monotonic() - start) * 1000
        return ProbeResult(
            name, url, True, 200, round(latency, 1),
            detail=(f"200 MCP {server.get('name', '?')} "
                    f"{server.get('version', '?')}, {len(tools)} tools"))
    except urllib.error.HTTPError as exc:
        return fail(exc.code, f"HTTP {exc.code}")
    except Exception as exc:  # noqa: BLE001 — a probe must never crash the cycle
        return fail(None, f"{type(exc).__name__}: {exc}")


def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 — missing/corrupt state starts fresh
        return {"endpoints": {}, "alerts": []}


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp.replace(path)


def fire_alert(command: str | None, text: str, payload: dict) -> None:
    print(text, flush=True)
    if not command:
        return
    env = dict(os.environ)
    env["FLEET_ALERT_TEXT"] = text
    env["FLEET_ALERT_JSON"] = json.dumps(payload)
    try:
        subprocess.run(command, shell=True, env=env, timeout=30,
                       capture_output=True, text=True)
    except Exception as exc:  # noqa: BLE001 — alerting must not crash the cycle
        print(f"[watchdog] alert-command failed: {exc}", file=sys.stderr)


def run_cycle(endpoints: list[tuple[str, str]], state: dict, threshold: int,
              alert_command: str | None, timeout: float = PROBE_TIMEOUT_S) -> int:
    now = utcnow()
    state.setdefault("endpoints", {})
    state.setdefault("alerts", [])
    state["last_cycle_at"] = iso(now)
    worst = 0
    for name, url in endpoints:
        if url.rstrip("/").endswith("/bridge/mcp"):
            res = probe_mcp(name, url, timeout)
        else:
            res = probe(name, url, timeout=timeout)
        ep = state["endpoints"].setdefault(name, {
            "url": url, "consecutive_failures": 0, "alerting": False,
            "first_failure_at": None, "alerted_at": None, "last_ok_at": None,
        })
        ep["url"] = url
        ep["last_probe"] = {
            "ok": res.ok, "http_status": res.http_status,
            "latency_ms": res.latency_ms, "detail": res.detail,
            "error": res.error, "observed_at": res.observed_at,
        }
        if res.ok:
            ep["last_ok_at"] = res.observed_at
            if ep["alerting"]:
                down_since = ep.get("first_failure_at")
                text = (f"[RECOVERED] {name} healthy again at {ist_str(now)} "
                        f"(down since {down_since}, probe {res.latency_ms} ms)")
                fire_alert(alert_command, text,
                           {"kind": "recovery", "endpoint": name, "url": url,
                            "down_since": down_since, "recovered_at": iso(now)})
                state["alerts"].append({"kind": "recovery", "endpoint": name,
                                         "at": iso(now), "down_since": down_since})
            ep["consecutive_failures"] = 0
            ep["alerting"] = False
            ep["first_failure_at"] = None
            ep["alerted_at"] = None
            print(f"[watchdog] {name} OK {res.http_status} {res.latency_ms} ms {res.detail}")
        else:
            if ep["consecutive_failures"] == 0:
                ep["first_failure_at"] = res.observed_at
            ep["consecutive_failures"] += 1
            reason = res.error or res.detail
            print(f"[watchdog] {name} FAIL #{ep['consecutive_failures']} {reason} "
                  f"({res.latency_ms} ms)")
            if ep["consecutive_failures"] >= threshold and not ep["alerting"]:
                ep["alerting"] = True
                ep["alerted_at"] = iso(now)
                first = dt.datetime.strptime(ep["first_failure_at"], "%Y-%m-%dT%H:%M:%SZ") \
                    .replace(tzinfo=dt.timezone.utc)
                latency_s = (now - first).total_seconds()
                text = (f"[CRITICAL] {name} DOWN: {reason} — {ep['consecutive_failures']} "
                        f"consecutive failed probes of {url}; first failure "
                        f"{ep['first_failure_at']}, alerted {iso(now)} "
                        f"(detection latency <= {latency_s:.0f}s + one probe interval)")
                fire_alert(alert_command, text,
                           {"kind": "down", "endpoint": name, "url": url,
                            "reason": reason, "first_failure_at": ep["first_failure_at"],
                            "alerted_at": iso(now), "detection_latency_s": latency_s})
                state["alerts"].append({"kind": "down", "endpoint": name, "at": iso(now),
                                         "reason": reason,
                                         "first_failure_at": ep["first_failure_at"],
                                         "detection_latency_s": latency_s})
            worst = max(worst, 1 if ep["alerting"] else 2)
    return worst


def status_exit(state: dict, max_age_s: float = 180.0) -> int:
    last = state.get("last_cycle_at")
    if not last:
        print("[watchdog] no cycle recorded")
        return 2
    age = (utcnow() - dt.datetime.strptime(last, "%Y-%m-%dT%H:%M:%SZ")
           .replace(tzinfo=dt.timezone.utc)).total_seconds()
    alerting = [n for n, ep in state.get("endpoints", {}).items() if ep.get("alerting")]
    print(f"[watchdog] last cycle {last} ({age:.0f}s ago); alerting: {alerting or 'none'}")
    if age > max_age_s:
        return 2
    return 1 if alerting else 0


def parse_endpoints(values: list[str] | None) -> list[tuple[str, str]]:
    if not values:
        env = os.environ.get("BRIDGE_GATEWAY_ENDPOINTS", "").strip()
        if not env:
            return list(DEFAULT_ENDPOINTS)
        values = [v.strip() for v in env.split(",") if v.strip()]
    out = []
    for v in values:
        name, _, url = v.partition("=")
        if not url:
            raise SystemExit(f"endpoint must be name=url, got: {v!r}")
        out.append((name.strip(), url.strip()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--once", action="store_true", help="one probe cycle (timer mode)")
    ap.add_argument("--interval", type=float, default=0, help="daemon mode: seconds between cycles")
    ap.add_argument("--status", action="store_true", help="liveness from the state file")
    ap.add_argument("--state", default=STATE_DEFAULT)
    ap.add_argument("--endpoint", action="append", help="name=url (repeatable)")
    ap.add_argument("--fail-threshold", type=int, default=FAIL_THRESHOLD_DEFAULT)
    ap.add_argument("--timeout", type=float, default=PROBE_TIMEOUT_S)
    ap.add_argument("--alert-command", default=os.environ.get("FLEET_ALERT_COMMAND") or None)
    args = ap.parse_args(argv)

    state_path = Path(args.state)
    if args.status:
        return status_exit(load_state(state_path))

    endpoints = parse_endpoints(args.endpoint)
    state = load_state(state_path)
    if args.interval > 0:
        while True:
            code = run_cycle(endpoints, state, args.fail_threshold,
                             args.alert_command, timeout=args.timeout)
            save_state(state_path, state)
            time.sleep(args.interval)
    code = run_cycle(endpoints, state, args.fail_threshold,
                     args.alert_command, timeout=args.timeout)
    save_state(state_path, state)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
