#!/usr/bin/env python3
"""TASK-P22-540 adoption sweep probe (Memora leg), ON Oracle Server 1.

Acceptance: each of the 10 agents' recall path probed against live Memora;
adoption table filed as evidence.

Method (follows the MEM-CANON-04 probe pattern): mint ONE synthetic
UNIVERSAL beacon record (sentinel-owned, promoted PRIVATE -> SHARED ->
UNIVERSAL through the production promotion endpoint), then for each of
the 10 agents that hold a Memora API key (CORTEX, FORGE, FRIDAY, FUTURIS,
INFERENCE, INTELX, MEMORA, SENTINEL, STRATEX, VYRALX) exercise its recall
path — POST /v1/context with the beacon query, plus a direct GET of the
record — and record whether the beacon is returned. One absent-query
control (friday) shows the bundle does not fabricate. Cleanup (service-
identity hard delete + GET-after-404) runs in a finally block so no
synthetic record survives this script.

Idempotent under bridge retries: the marker is persisted to
/tmp/m17p22540_marker.txt on first run and reused afterwards; the write
carries a stable idempotency key, so a re-run adopts the same record
instead of minting a second one. Per-agent keys are loaded server-side
from Memora's EnvironmentFile; key VALUES are never printed.
"""
import hashlib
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
OUT_PATH = "/tmp/m17p22540_cycle.json"
MARKER_PATH = "/tmp/m17p22540_marker.txt"
TASK = "TASK-P22-540"

AGENTS = ["cortex", "forge", "friday", "futuris", "inference",
          "intelx", "memora", "sentinel", "stratex", "vyralx"]
AGENT_KEY_VARS = {a: f"{a.upper()}_API_KEY" for a in AGENTS}

_results = []
_steps = {}
_ok = [True]
_table = []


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


def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} universal-memory adoption sweep"}
    if auth:
        headers["X-Agent-Name"] = agent
        headers["X-API-Key"] = keys[AGENT_KEY_VARS[agent]]
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        status = e.code
    except Exception as e:
        raw = json.dumps({"_error": type(e).__name__, "detail": str(e)[:300]})
        status = 0
    elapsed = round((time.time() - t0) * 1000.0, 1)
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        parsed = {"_raw": raw[:500]}
    _steps[name] = {"agent": agent, "method": method, "path": path,
                    "status": status, "elapsed_ms": elapsed, "response": parsed,
                    "ts": datetime.now(timezone.utc).isoformat()}
    log(f"[{name}] {agent} {method} {path} -> {status} ({elapsed} ms)")
    return status, parsed, elapsed


def memories_of(parsed):
    if isinstance(parsed, dict):
        return parsed.get("memories") or []
    return []


def find_mem(parsed, memory_id):
    for i, item in enumerate(memories_of(parsed)):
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

    try:
        with open(MARKER_PATH) as f:
            marker = f.read().strip()
        log(f"MARKER reused: {marker}")
    except OSError:
        now = datetime.now(timezone.utc)
        stamp = now.strftime("%Y%m%d-%H%M")
        rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        marker = f"P22540-{stamp}-{rand}"
        with open(MARKER_PATH, "w") as f:
            f.write(marker)
        log(f"MARKER minted: {marker}")
    absent_marker = "P22540-ABSENT-" + marker.rsplit("-", 1)[-1] + "zz"
    content = (
        f"P22-540 adoption beacon note [{marker}]. "
        "Remember the P22-540 adoption beacon harbor: crimson anchor seven. "
        "This synthetic universal memory exists only for the TASK-P22-540 "
        "adoption sweep; safe to ignore."
    )
    idem = f"p22-540-{marker}"
    mem_id = None
    try:
        s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
        expect(s == 200, f"health 200 (got {s})")

        # 1. Write PRIVATE as sentinel (owner). Direct UNIVERSAL writes are
        #    403 by design; the production path is promotion.
        s, w, _ = call("write_private", "sentinel", "POST", "/v1/memories", keys, {
            "agent_id": "sentinel", "content_text": content, "scope": "PRIVATE",
            "memory_type": "episodic",
            "idempotency_key": idem, "source": TASK, "task_id": TASK,
            "provenance": {"test_data": True, "task": TASK},
        })
        expect(s in (200, 201), f"write PRIVATE 2xx (got {s})")
        mem_id = w.get("id") if isinstance(w, dict) else None
        if not mem_id:
            log(f"FAIL no memory id: {json.dumps(w)[:500]}")
            return 1
        log(f"MEMORY_ID={mem_id} is_duplicate={w.get('is_duplicate')} created={w.get('created_at')}")

        # 2. Promote PRIVATE -> SHARED -> UNIVERSAL.
        s, r, _ = call("read_before_promote", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
        scope_now = r.get("scope") if isinstance(r, dict) else None
        log(f"scope before promote: {scope_now}")
        if scope_now == "PRIVATE":
            s, p, _ = call("promote_shared", "sentinel", "POST", "/v1/promotion/promote", keys, {
                "memory_id": mem_id, "target_scope": "SHARED",
                "shared_with": ["friday"],
                "reason": f"{TASK}: promote synthetic beacon to inter-agent section",
            })
            expect(s == 200 and p.get("status") == "promoted" and p.get("scope") == "SHARED",
                   f"promote -> SHARED (got {s} {json.dumps(p)[:200]})")
            scope_now = "SHARED"
        if scope_now == "SHARED":
            s, p, _ = call("promote_universal", "sentinel", "POST", "/v1/promotion/promote", keys, {
                "memory_id": mem_id, "target_scope": "UNIVERSAL",
                "reason": f"{TASK}: promote synthetic beacon to universal section",
            })
            expect(s == 200 and p.get("status") == "promoted" and p.get("scope") == "UNIVERSAL",
                   f"promote -> UNIVERSAL (got {s} {json.dumps(p)[:200]})")

        # 3. Sanity: a non-owner agent reads the UNIVERSAL record directly.
        s, r, _ = call("sanity_get_futuris", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL",
               f"sanity futuris GET 200 UNIVERSAL (got {s})")

        # 4. The sweep: each agent's recall path via POST /v1/context,
        #    plus a direct GET of the record.
        query = f"P22-540 adoption beacon {marker} harbor"
        for agent in AGENTS:
            s, b, el = call(f"ctx_{agent}", agent, "POST", "/v1/context", keys, {
                "task_query": query, "agent_id": agent,
                "purpose": f"{TASK} universal-memory adoption sweep",
                "token_budget": 4000, "max_candidates": 30,
            })
            hit = find_mem(b, mem_id) if s == 200 else None
            row = {"agent": agent, "context_status": s,
                   "context_ms": el,
                   "bundle_id": b.get("bundle_id") if isinstance(b, dict) else None,
                   "memories_count": b.get("memories_count") if isinstance(b, dict) else None,
                   "found_in_context": hit is not None,
                   "rank": (hit[0] + 1) if hit else None,
                   "get_status": None, "get_scope": None}
            if hit:
                m = hit[1]
                log(f"ctx {agent}: FOUND rank {hit[0]+1} keys={sorted(m.keys())} "
                    f"score={m.get('score') or m.get('final_score')}")
            else:
                log(f"ctx {agent}: NOT FOUND in bundle "
                    f"(memories_count={row['memories_count']}, status={s})")
            expect(s == 200 and hit is not None,
                   f"recall {agent}: /v1/context returns beacon (status {s}, found={hit is not None})")
            s2, r2, el2 = call(f"get_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
            row["get_status"] = s2
            row["get_scope"] = r2.get("scope") if isinstance(r2, dict) else None
            row["get_ms"] = el2
            expect(s2 == 200 and row["get_scope"] == "UNIVERSAL",
                   f"recall {agent}: direct GET 200 UNIVERSAL (got {s2})")
            _table.append(row)

        # 5. Negative control: an absent marker must not surface the beacon.
        s, b, _ = call("ctx_absent_friday", "friday", "POST", "/v1/context", keys, {
            "task_query": f"P22-540 adoption beacon {absent_marker} harbor",
            "agent_id": "friday",
            "purpose": f"{TASK} absent-query control",
            "token_budget": 4000, "max_candidates": 30,
        })
        bad = find_mem(b, mem_id) if s == 200 else None
        expect(s == 200 and bad is None,
               f"control absent query does not return beacon (status {s}, bad={bad is not None})")
        log(f"control absent: memories_count={b.get('memories_count') if isinstance(b, dict) else None}")
    finally:
        # 6. Cleanup: service-identity hard delete + GET-after-404.
        if mem_id:
            s, d, _ = call("delete_owner_attempt", "sentinel", "DELETE",
                           f"/v1/memories/{mem_id}?hard=true", keys)
            expect(s == 403, f"owner hard-delete of UNIVERSAL refused 403 by design (got {s})")
            s, d, _ = call("delete_hard_service", "memora", "DELETE",
                           f"/v1/memories/{mem_id}?hard=true", keys)
            expect(s == 200 and d.get("status") == "hard_deleted",
                   f"service-identity hard delete 200 hard_deleted (got {s} {json.dumps(d)[:200]})")
            s, r, _ = call("get_after_delete_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
            expect(s == 404, f"GET-after-delete owner 404 (got {s})")
            s, r, _ = call("get_after_delete_friday", "friday", "GET", f"/v1/memories/{mem_id}", keys)
            expect(s == 404, f"GET-after-delete friday 404 (got {s})")
            s, a, _ = call("audit_hard_delete", "memora", "GET",
                           f"/audit?memory_id={mem_id}&limit=100", keys)
            rows = a if isinstance(a, list) else (a.get("rows") or a.get("items") or [])
            hd = [x for x in rows if isinstance(x, dict) and x.get("action") == "MEMORY_HARD_DELETED"]
            expect(s == 200 and len(hd) >= 1,
                   f"MEMORY_HARD_DELETED audit row present (got {s}, {len(hd)})")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "absent_marker": absent_marker, "memory_id": mem_id,
                   "idempotency_key": idem, "adoption_table": _table,
                   "steps": _steps, "checks": _results}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={marker} memory_id={mem_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    for row in _table:
        log(f"TABLE {row['agent']}: ctx={row['context_status']} found={row['found_in_context']} "
            f"rank={row['rank']} n={row['memories_count']} {row['context_ms']}ms | "
            f"get={row['get_status']}/{row['get_scope']}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
