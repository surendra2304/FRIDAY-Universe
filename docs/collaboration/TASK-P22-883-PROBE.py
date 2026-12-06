#!/usr/bin/env python3
"""TASK-P22-883 live-proof cycle (run 87) attempt 4, executed ON Oracle Server 1.

Loads the memora agent key server-side from Memora's own EnvironmentFile
(/opt/friday_universe/Memora/.env) in-process and calls the live Memora
service on 127.0.0.1:8002 only. The key value is NEVER printed, logged,
nor copied off the server. Full per-step responses go to /tmp/p22883_cycle_r4.json;
stdout carries only a short summary (status codes, ids, scopes).
Adapted from /tmp/p22887_cycle.py (P22-887 run 88); attempt 4 uses distinct wording: attempts 1-3 coalesced to run 1's record (near-duplicate Jaccard 0.9 >= 0.85 threshold); artifact /tmp/p22883_cycle_r4.json.
"""
import json
import random
import string
import urllib.request
import urllib.error
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/p22883_cycle_r4.json"

def load_key(path):
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "MEMORA_API_KEY":
                return v.strip().strip('"').strip("'")
    raise RuntimeError("MEMORA_API_KEY not found in EnvironmentFile")

def call(method, path, key, body=None, agent="memora", headers_extra=None, no_key=False):
    headers = {"Content-Type": "application/json", "X-Access-Purpose": "TASK-P22-883 live proof run 87"}
    if not no_key:
        headers["X-Agent-Name"] = agent
        headers["X-API-Key"] = key
    if headers_extra:
        headers.update(headers_extra)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"{}")
        except Exception:
            return e.code, {"raw": raw.decode(errors="replace")[:500]}

def main():
    key = load_key(ENV_PATH)
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M")
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    marker = f"P22883-{stamp}-{rand}"
    content = (
        f"Attempt 4 fresh-cycle note - TASK-P22-883: distinct-wording live "
        f"verification pass for Memora's private, shared and universal memory "
        f"sections, exercising a new write followed by promotion reads. "
        f"Synthetic probe entry only; holds no user data. Tag {marker}."
    )
    idem = f"p22-883-proof-{marker}"
    steps = {}
    log = []

    def record(name, status, payload):
        steps[name] = {"status": status, "payload": payload}
        log.append(f"{name}: HTTP {status}")

    # 0. Health
    s, p = call("GET", "/health", key)
    record("health", s, p)

    # 1a. Fail-closed: no credentials at all (expect 401)
    s, p = call("POST", "/v1/memories", key, {
        "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem + "-noauth",
        "source": "TASK-P22-883", "task_id": "TASK-P22-883",
    }, no_key=True)
    record("write_no_auth", s, p)

    # 1b. Fail-closed write attempt as another agent (expect 403)
    s, p = call("POST", "/v1/memories", key, {
        "agent_id": "muse_12", "content_text": content,
        "scope": "PRIVATE", "idempotency_key": idem + "-as12",
        "source": "TASK-P22-883", "task_id": "TASK-P22-883",
    })
    record("write_as_muse_12", s, p)

    # 2. Write as memora, PRIVATE
    s, p = call("POST", "/v1/memories", key, {
        "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem, "source": "TASK-P22-883",
        "task_id": "TASK-P22-883",
    })
    record("write_private", s, p)
    mem_id = p.get("id") if isinstance(p, dict) else None
    if not mem_id:
        print("WRITE FAILED — no memory id")
        print(json.dumps(steps, indent=2)[:2000])
        with open(OUT_PATH, "w") as f:
            json.dump({"marker": marker, "steps": steps}, f, indent=2, default=str)
        return 1

    # 3. Read (private)
    s, p = call("GET", f"/v1/memories/{mem_id}", key)
    record("read_private", s, p)

    # 4. Promote to SHARED
    s, p = call("POST", "/v1/promotion/promote", key, {
        "memory_id": mem_id, "target_scope": "SHARED",
        "shared_with": ["*"], "reason": "TASK-P22-883 run 87: promote to inter-agent",
    })
    record("promote_shared", s, p)

    # 5. Read (shared)
    s, p = call("GET", f"/v1/memories/{mem_id}", key)
    record("read_shared", s, p)

    # 6. Promote to UNIVERSAL
    s, p = call("POST", "/v1/promotion/promote", key, {
        "memory_id": mem_id, "target_scope": "UNIVERSAL",
        "reason": "TASK-P22-883 run 87: promote to universal",
    })
    record("promote_universal", s, p)

    # 7. Read (universal)
    s, p = call("GET", f"/v1/memories/{mem_id}", key)
    record("read_universal", s, p)

    # 8. Search marker
    s, p = call("GET", f"/v1/memories/search?q={marker}&limit=10", key)
    record("search_marker", s, p)

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": mem_id,
                   "idempotency_key": idem, "steps": steps}, f, indent=2, default=str)

    print(f"MARKER={marker}")
    print(f"MEMORY_ID={mem_id}")
    print(f"IDEMPOTENCY={idem}")
    for line in log:
        print(line)
    wp = steps["write_private"]["payload"]
    if isinstance(wp, dict):
        print(f"write namespace={wp.get('namespace_id')} owner={wp.get('owner_id')} agent={wp.get('agent_id')} created={wp.get('created_at')} lifecycle={wp.get('lifecycle')} duplicate={wp.get('is_duplicate')}")
    for name in ("read_private", "read_shared", "read_universal"):
        payload = steps[name]["payload"]
        scope = payload.get("scope") if isinstance(payload, dict) else "?"
        created = payload.get("created_at") if isinstance(payload, dict) else "?"
        print(f"{name} scope={scope} created={created}")
    for name in ("promote_shared", "promote_universal"):
        payload = steps[name]["payload"]
        if isinstance(payload, dict):
            print(f"{name} status_field={payload.get('status')} scope={payload.get('scope')} from={payload.get('from_scope')} path={payload.get('path')}")
    hits = steps["search_marker"]["payload"]
    if isinstance(hits, list):
        print(f"search hits={len(hits)} ids={[h.get('id') for h in hits]}")
    elif isinstance(hits, dict):
        items = hits.get("results") or hits.get("memories") or hits.get("items") or []
        print(f"search hits={len(items)} ids={[h.get('id') for h in items if isinstance(h, dict)]} keys={list(hits.keys())}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
