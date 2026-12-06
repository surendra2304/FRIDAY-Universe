#!/usr/bin/env python3
"""Bridge MCP run_shell driver for the VOI-034 acceptance run 19.

Usage:
  bridge_run.py <server:1|2> <name> <command...>
Runs the command on the given server via the bridge MCP, saves the full
raw result text to logs/<name>.txt, prints a short summary to stdout.
For long commands, pass a command that backgrounds itself and writes to
a log file on the server; then poll with:
  bridge_run.py <server> <name> "cat /tmp/inf023_<x>.log; <status checks>"
Session id cached in /tmp/mcp-session.txt (shared with mcp-call.py).
"""
import json, sys, urllib.request, urllib.error, http.client
from datetime import datetime, timezone

BASE = "https://friday-universe.duckdns.org/bridge/mcp"
SESS_FILE = "/home/hatch/workspace/workreq-1100-1203/.mcp-session"
LOGDIR = "/home/hatch/workspace/workreq-1100-1203/logs"


def _post(body, session=None):
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(), method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json, text/event-stream")
    if session:
        req.add_header("Mcp-Session-Id", session)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            try:
                return resp.status, resp.read().decode("utf-8", errors="replace"), resp.headers.get("Mcp-Session-Id")
            except http.client.IncompleteRead as e:
                return resp.status, e.partial.decode("utf-8", errors="replace"), resp.headers.get("Mcp-Session-Id")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace"), None


def _parse_sse(raw):
    for line in raw.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return {}


def get_session():
    try:
        with open(SESS_FILE) as fh:
            sid = fh.read().strip()
        if sid:
            return sid
    except OSError:
        pass
    status, raw, sid = _post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                   "clientInfo": {"name": "muse1-p22413", "version": "0.1"}},
    })
    if not sid:
        raise SystemExit(f"initialize failed: {status} {raw[:500]}")
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, session=sid)
    with open(SESS_FILE, "w") as fh:
        fh.write(sid)
    return sid


def run_shell(server, command, timeout=120):
    sid = get_session()
    status, raw, _ = _post({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "run_shell",
                   "arguments": {"command": command, "server": server, "timeout": timeout}},
    }, session=sid)
    d = _parse_sse(raw)
    result = d.get("result", d)
    text = ""
    if isinstance(result, dict) and "structuredContent" in result:
        text = json.dumps(result["structuredContent"], indent=1)
    elif isinstance(result, dict) and "content" in result:
        text = "\n".join(p.get("text", "") for p in result["content"])
    else:
        text = json.dumps(result, indent=1)
    return status, text, bool(isinstance(result, dict) and result.get("isError"))


def main():
    import os
    server, name = int(sys.argv[1]), sys.argv[2]
    command = " ".join(sys.argv[3:])
    started_utc = datetime.now(timezone.utc)
    os.makedirs(LOGDIR, exist_ok=True)
    status, text, is_err = run_shell(server, command)
    ended_utc = datetime.now(timezone.utc)
    with open(f"{LOGDIR}/{name}.txt", "w") as fh:
        fh.write(f"# server={server} started_utc={started_utc.isoformat()} "
                 f"ended_utc={ended_utc.isoformat()} http={status} isError={is_err}\n")
        fh.write(f"# command: {command}\n\n")
        fh.write(text)
    print(f"[{name}] http={status} isError={is_err} chars={len(text)} "
          f"utc={started_utc.strftime('%H:%M:%S')}->{ended_utc.strftime('%H:%M:%S')}")
    print(text[:6000])
    if is_err:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
