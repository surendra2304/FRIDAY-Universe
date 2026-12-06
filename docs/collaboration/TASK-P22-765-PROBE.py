"""TASK-P22-765 diagnostic probe — IntelX fleet-fetch ReadTimeout.

Run ON IntelX-Server (server 6) with the Futuris venv python:
  /opt/friday_universe/venv312/bin/python /tmp/TASK-P22-765-PROBE.py

What it checks (read-only; the API key is read from the Futuris .env into
memory only and is NEVER printed, logged, or written anywhere):
  1. Futuris.service + IntelX.service state (MainPID, NRestarts).
  2. Journal ReadTimeout lines for Futuris in the last 8h (count + last 3).
  3. The live fetch, same payload/headers as the client, at 1.5s (the old
     client timeout) and at 15s (proves the server answers, just slowly).

Prints one compact JSON summary. Exit 0 always (diagnosis, not a gate).
"""

import asyncio
import json
import os
import subprocess
import time
from urllib.parse import urlparse

import httpx

FUTURIS_ENV = "/opt/friday_universe/Futuris/.env"


def load_env(path):
    out = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def systemctl_show(unit):
    r = subprocess.run(
        ["systemctl", "show", unit,
         "--property=ActiveState,MainPID,NRestarts", "--no-pager"],
        capture_output=True, text=True, timeout=30,
    )
    d = {}
    for line in r.stdout.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k] = v
    return d


def journal_readtimeout_lines(hours=8):
    r = subprocess.run(
        ["journalctl", "-u", "Futuris.service", "--since", f"{hours} hours ago",
         "--no-pager"],
        capture_output=True, text=True, timeout=60,
    )
    hits = [ln for ln in r.stdout.splitlines() if "readtimeout" in ln.lower()]
    return hits


async def fetch_once(url, key, target, timeout):
    payload = {"forecast_target": target, "horizon": "24h",
               "requesting_context": {"domain": "general", "lookback_days": 7}}
    headers = {"Authorization": f"Bearer {key}", "X-API-Key": key,
               "Content-Type": "application/json", "Accept": "application/json"}
    t0 = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                url.rstrip("/") + "/api/v1/futuris/context",
                json=payload, headers=headers)
        dt = time.monotonic() - t0
        try:
            n_findings = len(resp.json().get("research_findings", []))
        except Exception:
            n_findings = None
        return {"target": target, "timeout_s": timeout,
                "status": resp.status_code, "elapsed_s": round(dt, 3),
                "findings": n_findings}
    except Exception as exc:  # noqa: BLE001 - report the failure mode
        return {"target": target, "timeout_s": timeout,
                "status": type(exc).__name__, "elapsed_s": round(time.monotonic() - t0, 3),
                "findings": None}


async def main():
    env = load_env(FUTURIS_ENV)
    url = env.get("INTELX_URL", "")
    key = env.get("INTELX_API_KEY", "")
    host = urlparse(url)
    host_only = (host.scheme + "://" + host.netloc) if host.netloc else "(unset)"
    lines = journal_readtimeout_lines(8)
    repro = [
        await fetch_once(url, key, "friday:fleet:forecast_demand_24h", 1.5),
        await fetch_once(url, key, "friday:fleet:forecast_demand_24h", 15.0),
        await fetch_once(url, key, "intelx:research:finding_volume_24h", 15.0),
    ]
    summary = {
        "probe": "TASK-P22-765",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "intelx_url_host": host_only,
        "key_present": bool(key),
        "futuris_service": systemctl_show("Futuris.service"),
        "intelx_service": systemctl_show("IntelX.service"),
        "journal_readtimeout_8h": len(lines),
        "journal_readtimeout_last3": lines[-3:],
        "fetch_repro": repro,
    }
    print(json.dumps(summary, indent=1))
    with open("/tmp/m002_p22765_probe.json", "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    asyncio.run(main())
