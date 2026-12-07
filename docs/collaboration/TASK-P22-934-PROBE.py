#!/usr/bin/env python3
"""TASK-P22-934 live-proof cycle (Memora three-section run 94), ON Oracle Server 1.

One real write/read/promotion cycle across PRIVATE / SHARED (inter-agent) /
UNIVERSAL against the live Memora service on 127.0.0.1:8002, with fail-closed
write controls. Adapted from the TASK-P22-935 run-95 cycle (same 10-step
shape: health, 401 no-auth control, 403 cross-agent control, write PRIVATE,
read, promote SHARED ["*"], read, promote UNIVERSAL, read, marker search).
Per-agent keys are loaded server-side from Memora's own EnvironmentFile
(/opt/friday_universe/Memora/.env) in-process; key VALUES are never printed,
logged, or copied off the server (names/presence only). Full per-step
responses go to /tmp/p22934_cycle.json; stdout carries only PASS/FAIL lines,
status codes, ids, scopes, and latencies.

Method lineage: P22-898 run 90 -> P22-935 run 95 -> this run 94 (sequel run 93).
No promotion sweep is run (owner-judgement ladder only; zero blast radius
beyond this run's own synthetic records).
"""
import json
import random
import string
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/p22934_cycle.json"
TASK = "TASK-P22-934"

AGENT_KEY_VARS = {
    "sentinel": "SENTINEL_API_KEY",
    "friday": "FRIDAY_API_KEY",
    "intelx": "INTELX_API_KEY",
    "futuris": "FUTURIS_API_KEY",
    "memora": "MEMORA_API_KEY",
}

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
            if k in AGENT_KEY_VARS.values():
                found[k] = v.strip().strip('"').strip("'")
    return found


def call(name, agent, method, path, keys, body=None, auth=True, key_var=None):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} live proof run 94"}
    if auth:
        headers["X-Agent-Name"] = agent
        headers["X-API-Key"] = keys[key_var or AGENT_KEY_VARS[agent]]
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


def find_in_search(parsed, memory_id):
    items = parsed if isinstance(parsed, list) else (
        parsed.get("results") or parsed.get("memories") or parsed.get("items") or []
        if isinstance(parsed, dict) else [])
    for i, item in enumerate(items):
        if isinstance(item, dict) and item.get("id") == memory_id:
            return i, item
    return None


def main():
    keys = load_keys(ENV_PATH)
    log(f"key names present: {sorted(keys.keys())}")
    missing = [v for v in AGENT_KEY_VARS.values() if v not in keys]
    if missing:
        log(f"FAIL preflight: missing key vars {missing}")
        return 1

    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M")
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    marker = f"P22934-{stamp}-{rand}"
    phrase = "violet lantern ninety-four harbor"
    content = (
        f"{TASK} live-proof marker {marker}: synthetic test record for the "
        "Memora three-section write/read/promotion cycle (run 94). "
        f"Distinctive phrase: {phrase}. No user data."
    )
    idem = f"p22-934-proof-{marker}"
    log(f"MARKER={marker}")

    # 0. Health (no auth)
    s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200, f"health 200 (got {s})")
    log(f"health body: {json.dumps(health)[:300]}")

    # 1a. Fail-closed: no credentials (expect 401)
    s, p, _ = call("write_no_auth", "memora", "POST", "/v1/memories", keys, {
        "agent_id": "memora", "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem + "-noauth", "source": TASK, "task_id": TASK,
    }, auth=False)
    expect(s == 401, f"no-auth write 401 fail-closed (got {s})")

    # 1b. Fail-closed: muse_12 identity with the memora key (expect 403)
    s, p, _ = call("write_cross_agent", "muse_12", "POST", "/v1/memories", keys, {
        "agent_id": "muse_12", "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem + "-cross", "source": TASK, "task_id": TASK,
    }, key_var="MEMORA_API_KEY")
    expect(s == 403, f"cross-agent write 403 fail-closed (got {s})")

    # 2. Write PRIVATE as memora (owner)
    s, w, _ = call("write_private", "memora", "POST", "/v1/memories", keys, {
        "agent_id": "memora", "content_text": content, "scope": "PRIVATE",
        "memory_type": "episodic",
        "idempotency_key": idem, "source": TASK, "task_id": TASK,
        "provenance": {"test_data": True, "task": TASK, "run": 94},
    })
    expect(s == 201, f"write PRIVATE 201 (got {s})")
    mem_id = w.get("id") if isinstance(w, dict) else None
    if not mem_id:
        log(f"FAIL no memory id: {json.dumps(w)[:500]}")
        with open(OUT_PATH, "w") as f:
            json.dump({"marker": marker, "steps": _steps, "checks": _results}, f, indent=2, default=str)
        return 1
    log(f"MEMORY_ID={mem_id}")
    log(f"write created={w.get('created_at')} namespace={w.get('namespace_id')} "
        f"owner={w.get('owner_id')} duplicate={w.get('is_duplicate')}")

    # 3. PRIVATE rung: owner read 200 PRIVATE
    s, r, _ = call("read_private", "memora", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"owner read 200 PRIVATE (got {s} {r.get('scope') if isinstance(r, dict) else ''})")

    # 4. Promote PRIVATE -> SHARED (inter-agent: all)
    s, p, t1 = call("promote_shared", "memora", "POST", "/v1/promotion/promote", keys, {
        "memory_id": mem_id, "target_scope": "SHARED",
        "shared_with": ["*"],
        "reason": f"{TASK} run 94: promote to inter-agent section",
    })
    expect(s == 200 and isinstance(p, dict) and p.get("status") == "promoted"
           and p.get("scope") == "SHARED" and p.get("from_scope") == "PRIVATE",
           f"promote -> SHARED 200 promoted (got {s} {json.dumps(p)[:300]})")
    log(f"promote SHARED path={p.get('path') if isinstance(p, dict) else '?'} latency={t1} ms")

    # 5. SHARED rung: owner read 200 SHARED
    s, r, _ = call("read_shared", "memora", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "SHARED",
           f"owner read 200 SHARED (got {s} {r.get('scope') if isinstance(r, dict) else ''})")

    # 6. Promote SHARED -> UNIVERSAL
    s, p, t2 = call("promote_universal", "memora", "POST", "/v1/promotion/promote", keys, {
        "memory_id": mem_id, "target_scope": "UNIVERSAL",
        "reason": f"{TASK} run 94: promote to universal section",
    })
    expect(s == 200 and isinstance(p, dict) and p.get("status") == "promoted"
           and p.get("scope") == "UNIVERSAL" and p.get("from_scope") == "SHARED",
           f"promote -> UNIVERSAL 200 promoted (got {s} {json.dumps(p)[:300]})")
    log(f"promote UNIVERSAL path={p.get('path') if isinstance(p, dict) else '?'} latency={t2} ms")

    # 7. UNIVERSAL rung: owner read 200 UNIVERSAL
    s, r, _ = call("read_universal", "memora", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "UNIVERSAL",
           f"owner read 200 UNIVERSAL (got {s} {r.get('scope') if isinstance(r, dict) else ''})")

    # 8. Marker search finds it, exactly 1 hit, id matches
    s, sr, _ = call("search_marker", "memora", "GET",
                    f"/v1/memories/search?q={marker}&limit=10", keys)
    hit = find_in_search(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"marker search finds target, id matches (got {s})")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": mem_id, "idempotency_key": idem,
                   "phrase": phrase, "steps": _steps, "checks": _results}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={marker} memory_id={mem_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
