#!/usr/bin/env python3
"""TASK-MEM-CANON-04 probe 1 (Memora leg), ON Oracle Server 1.

AC-01: a genuine UNIVERSAL record is returned by universal query with
identity / content / provenance. AC-03 (Memora level): absent-fact queries
return no hit carrying the absent fact.

Creates ONE synthetic record (sentinel-owned), promotes PRIVATE -> SHARED
(friday) -> UNIVERSAL through the production promotion endpoint, verifies
cross-agent universal retrieval, and leaves the record alive for probe 2
(the FRIDAY /api/chat adoption leg). Cleanup is probe 3.

Idempotent under bridge retries: the marker is persisted to
/tmp/memcan04_marker.txt on first run and reused afterwards; the write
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
OUT_PATH = "/tmp/memcan04_cycle.json"
MARKER_PATH = "/tmp/memcan04_marker.txt"
TASK = "TASK-MEM-CANON-04"

AGENT_KEY_VARS = {
    "sentinel": "SENTINEL_API_KEY",
    "friday": "FRIDAY_API_KEY",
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


def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} universal adoption proof"}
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


def hits_of(parsed):
    if isinstance(parsed, list):
        return parsed
    if isinstance(parsed, dict):
        return parsed.get("results") or parsed.get("memories") or parsed.get("items") or []
    return []


def find_hit(parsed, memory_id):
    for i, item in enumerate(hits_of(parsed)):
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

    # Stable marker across re-runs (bridge-retry guard).
    try:
        with open(MARKER_PATH) as f:
            marker = f.read().strip()
        log(f"MARKER reused: {marker}")
    except OSError:
        now = datetime.now(timezone.utc)
        stamp = now.strftime("%Y%m%d-%H%M")
        rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        marker = f"MEMCAN04-{stamp}-{rand}"
        with open(MARKER_PATH, "w") as f:
            f.write(marker)
        log(f"MARKER minted: {marker}")
    absent_marker = "MEMCAN04-ABSENT-" + marker.rsplit("-", 1)[-1] + "zz"
    content = (
        f"MEM-CANON-04 verification beacon note [{marker}]. "
        "Remember the MEM-CANON-04 beacon harbor: amber tide nine. "
        "Remember the MEM-CANON-04 beacon code word: velvet compass. "
        "This synthetic universal memory exists only for the MEM-CANON-04 "
        "adoption proof; safe to ignore."
    )
    idem = f"mem-canon-04-{marker}"

    s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200, f"health 200 (got {s})")

    # 1. Write PRIVATE as sentinel (owner). Direct UNIVERSAL writes are
    #    403 by design (P22-421); the production path is promotion.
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
        with open(OUT_PATH, "w") as f:
            json.dump({"marker": marker, "steps": _steps, "checks": _results}, f, indent=2, default=str)
        return 1
    log(f"MEMORY_ID={mem_id} is_duplicate={w.get('is_duplicate')} created={w.get('created_at')}")

    # 2. PRIVATE rung controls.
    s, r, _ = call("read_private_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE", f"owner read 200 PRIVATE (got {s})")
    s, r, _ = call("read_private_friday", "friday", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"friday read 404 at PRIVATE (got {s})")

    # 3. Promote to SHARED (friday), then UNIVERSAL. On a re-run the record
    #    is already UNIVERSAL; promotion calls then report current scope.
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
        s, r, _ = call("read_shared_friday", "friday", "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 200 and r.get("scope") == "SHARED", f"friday read 200 SHARED (got {s})")
        s, r, _ = call("read_shared_futuris", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 404, f"futuris read 404 at SHARED (got {s})")
        scope_now = "SHARED"
    if scope_now == "SHARED":
        s, p, _ = call("promote_universal", "sentinel", "POST", "/v1/promotion/promote", keys, {
            "memory_id": mem_id, "target_scope": "UNIVERSAL",
            "reason": f"{TASK}: promote synthetic beacon to universal section",
        })
        expect(s == 200 and p.get("status") == "promoted" and p.get("scope") == "UNIVERSAL",
               f"promote -> UNIVERSAL (got {s} {json.dumps(p)[:200]})")

    # 4. AC-01: universal query returns the genuine record with
    #    identity / content / provenance, for a non-owner agent.
    s, r, _ = call("ac01_get_futuris", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "UNIVERSAL", f"AC-01 futuris GET 200 UNIVERSAL (got {s})")
    expect(r.get("id") == mem_id, "AC-01 identity: id matches")
    expect(marker in str(r.get("content_text", "")), "AC-01 content: marker present")
    expect("amber tide nine" in str(r.get("content_text", "")), "AC-01 content: harbor fact present")
    prov = r.get("provenance") or {}
    expect(prov.get("created_by") == "sentinel", f"AC-01 provenance created_by sentinel (got {prov.get('created_by')})")
    expect(prov.get("task") == TASK, f"AC-01 provenance task (got {prov.get('task')})")
    expect(r.get("source") == TASK and r.get("task_id") == TASK, "AC-01 source/task_id fields")
    recomputed = hashlib.sha256(str(r.get("content_text", "")).encode()).hexdigest()
    expect(prov.get("content_sha256") == recomputed,
           f"AC-01 provenance content_sha256 recomputes (filed {str(prov.get('content_sha256'))[:16]} recomputed {recomputed[:16]})")
    log(f"AC-01 record: owner_agent={r.get('owner_agent')} agent_id={r.get('agent_id')} "
        f"created_at={r.get('created_at')} lifecycle_state={r.get('lifecycle_state')} "
        f"namespace_id={r.get('namespace_id')}")

    q = urllib.parse.quote(marker)
    s, sr, _ = call("ac01_search_marker_futuris", "futuris", "GET",
                    f"/v1/memories/search?q={q}&limit=10", keys)
    hit = find_hit(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"AC-01 marker search finds record for futuris (got {s})")
    if hit:
        log(f"AC-01 marker search: rank {hit[0] + 1}, keyword_score {hit[1].get('keyword_score')}, "
            f"final_score {hit[1].get('final_score')}, owner_name {hit[1].get('owner_name')}, "
            f"match_reasons {hit[1].get('match_reasons')}")
    q2 = urllib.parse.quote("MEM-CANON-04 beacon harbor")
    s, sr, _ = call("ac01_search_phrase_friday", "friday", "GET",
                    f"/v1/memories/search?q={q2}&limit=10", keys)
    hit = find_hit(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"AC-01 phrase search finds record for friday (got {s})")
    if hit:
        log(f"AC-01 phrase search friday: rank {hit[0] + 1}, keyword_score {hit[1].get('keyword_score')}, "
            f"final_score {hit[1].get('final_score')}, match_reasons {hit[1].get('match_reasons')}")

    s, a, _ = call("ac01_audit", "memora", "GET",
                   f"/audit?memory_id={mem_id}&limit=100", keys)
    rows = hits_of(a)
    promos = [x for x in rows if isinstance(x, dict) and "PROMOT" in str(x.get("action", "")).upper()]
    expect(s == 200 and len(promos) >= 2, f"AC-01 audit promotion rows >=2 (got {s}, {len(promos)})")
    for x in promos:
        d = x.get("details", {}) if isinstance(x.get("details"), dict) else {}
        log(f"audit promotion: {d.get('from_scope')}->{d.get('to_scope')} path={d.get('path')} ts={x.get('timestamp')}")

    # 5. AC-03 (Memora level): absent facts are not returned as hits.
    qa = urllib.parse.quote(absent_marker)
    s, sr, _ = call("ac03_search_absent_marker", "futuris", "GET",
                    f"/v1/memories/search?q={qa}&limit=10", keys)
    bad = [h for h in hits_of(sr) if absent_marker in str(h.get("content_text", ""))]
    expect(s == 200 and not bad, f"AC-03 absent-marker search returns no hit carrying the absent fact (got {s}, bad={len(bad)})")
    top = hits_of(sr)[0] if hits_of(sr) else {}
    log(f"AC-03 absent search: n_hits={len(hits_of(sr))} top_final={top.get('final_score')} top_kw={top.get('keyword_score')}")
    q99 = urllib.parse.quote("MEM-CANON-99 beacon harbor")
    s, sr, _ = call("ac03_search_99", "futuris", "GET",
                    f"/v1/memories/search?q={q99}&limit=10", keys)
    bad = [h for h in hits_of(sr) if "MEM-CANON-99" in str(h.get("content_text", ""))]
    expect(s == 200 and not bad, f"AC-03 MEM-CANON-99 search returns no hit carrying MEM-CANON-99 (got {s}, bad={len(bad)})")
    log(f"AC-03 99 search: n_hits={len(hits_of(sr))} ids={[str(h.get('id'))[:8] for h in hits_of(sr)[:5]]}")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "absent_marker": absent_marker, "memory_id": mem_id,
                   "idempotency_key": idem, "steps": _steps, "checks": _results}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={marker} absent={absent_marker} memory_id={mem_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
