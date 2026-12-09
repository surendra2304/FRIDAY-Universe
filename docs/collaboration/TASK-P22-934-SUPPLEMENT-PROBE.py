#!/usr/bin/env python3
"""TASK-P22-934 supplementary probe (Memora run 94), ON Oracle Server 1.

Standalone re-probe of ONLY the failed cross-agent control from the main
cycle run — the main cycle itself is NOT re-run (single live record
833d8363-34f3-482f-ab78-d1fc253b3910 stands). Root cause of the first
attempt's 503: the script put the unconfigured agent name 'muse_12' in the
X-Agent-Name header, so the server 503'd ("No configured credential for
agent 'muse_12'") before reaching the identity-mismatch check. The
canonical control (per the run-20 probe and the 935/845 runs) is: header
agent + key = a configured agent (memora), body agent_id = a different
agent (muse_12) -> 403 "agent does not match authenticated identity".
This probe runs that corrected shape once, then re-verifies the live
record (GET by id + marker search exactly 1 hit) to prove the failed
attempts created nothing. Key values are never printed, logged, or
copied off the server.
"""
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/p22934_supplement.json"
TASK = "TASK-P22-934"
MEMORY_ID = "833d8363-34f3-482f-ab78-d1fc253b3910"
MARKER = "P22934-20261207-1847-pb6a3i"

_results = []
_steps = {}
_ok = [True]


def log(msg):
    print(msg, flush=True)


def expect(cond, label):
    cond = bool(cond)
    log(("PASS " if cond else "FAIL ") + label)
    if not cond:
        _ok[0] = False
    _results.append({"label": label, "pass": cond})
    return cond


def load_keys(path):
    found = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            if k == "MEMORA_API_KEY":
                found[k] = v.strip().strip('"').strip("'")
    return found


def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} live proof run 94 supplement"}
    if auth:
        headers["X-Agent-Name"] = agent
        headers["X-API-Key"] = keys["MEMORA_API_KEY"]
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        status = e.code
    elapsed = round((time.time() - t0) * 1000.0, 1)
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        parsed = {"_raw": raw[:500]}
    _steps[name] = {"agent": agent, "method": method, "path": path,
                    "status": status, "elapsed_ms": elapsed, "response": parsed}
    log(f"[{name}] {agent} {method} {path} -> {status} ({elapsed} ms)")
    return status, parsed, elapsed


def main():
    keys = load_keys(ENV_PATH)
    log(f"key names present: {sorted(keys.keys())}")
    if "MEMORA_API_KEY" not in keys:
        log("FAIL preflight: MEMORA_API_KEY missing")
        return 1
    content = (
        f"{TASK} live-proof marker {MARKER}: synthetic test record for the "
        "Memora three-section write/read/promotion cycle (run 94). "
        "Distinctive phrase: violet lantern ninety-four harbor. No user data."
    )
    idem = f"p22-934-proof-{MARKER}-cross2"

    # Corrected cross-agent control: header memora + memora key, body agent muse_12.
    s, p, _ = call("write_cross_agent_corrected", "memora", "POST", "/v1/memories", keys, {
        "agent_id": "muse_12", "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem, "source": TASK, "task_id": TASK,
    })
    expect(s == 403, f"corrected cross-agent write 403 fail-closed (got {s})")
    log(f"403 body: {json.dumps(p)[:300]}")

    # Re-verify the live record by id.
    s, r, _ = call("reprobe_read_universal", "memora", "GET", f"/v1/memories/{MEMORY_ID}", keys)
    expect(s == 200 and r.get("scope") == "UNIVERSAL",
           f"re-probe read 200 UNIVERSAL (got {s} {r.get('scope') if isinstance(r, dict) else ''})")
    expect(MARKER in json.dumps(r), "marker present in re-probed record")

    # Marker search: exactly 1 hit, the same id (proves failed attempts created nothing).
    s, sr, _ = call("reprobe_search_marker", "memora", "GET",
                    f"/v1/memories/search?q={MARKER}&limit=10", keys)
    items = sr if isinstance(sr, list) else (sr.get("results") or sr.get("memories") or sr.get("items") or [])
    expect(s == 200 and len(items) == 1 and items[0].get("id") == MEMORY_ID,
           f"marker search exactly 1 hit, id matches (got {s}, {len(items)} hits)")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": MARKER, "memory_id": MEMORY_ID, "steps": _steps,
                   "checks": _results,
                   "note": "Standalone re-probe of the failed 403 control only; main cycle not re-run."},
                  f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_results)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
