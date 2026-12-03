#!/usr/bin/env python3
"""TASK-P22-538 probe 3 (consumer trace + cleanup), ON Oracle Server 1.

Trace: Memora audit rows for the synthetic memory_id.
Cleanup: hard-delete the synthetic UNIVERSAL record (service identity —
UNIVERSAL records are fabric-owned; owner delete is 403 by design) and
prove GET-after-404 plus marker-search absence. Derived-record
detection keys on the unique marker only and deletes nothing whose
provenance task is not TASK-P22-538.

Inputs (argv): marker, memory_id.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/p22538_cleanup.json"
TASK = "TASK-P22-538"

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


def call(name, agent, method, path, keys, body=None):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} trace and cleanup",
               "X-Agent-Name": agent,
               "X-API-Key": keys[AGENT_KEY_VARS[agent]]}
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


def main():
    marker, memory_id = sys.argv[1], sys.argv[2]
    keys = load_keys(ENV_PATH)
    log(f"marker={marker} memory_id={memory_id}")

    s, a, _ = call("audit_trace", "memora", "GET",
                   f"/audit?memory_id={memory_id}&limit=200", keys)
    rows = hits_of(a)
    expect(s == 200, f"audit trace 200 (got {s})")
    log(f"audit rows for record: {len(rows)}")
    for x in rows:
        if isinstance(x, dict):
            d = x.get("details", {}) if isinstance(x.get("details"), dict) else {}
            log(f"audit: ts={x.get('timestamp')} action={x.get('action')} "
                f"actor={x.get('actor_id')} reason={str(d.get('reason'))[:90]}")

    q = urllib.parse.quote(marker)
    s, sr, _ = call("pre_cleanup_search", "futuris", "GET",
                    f"/v1/memories/search?q={q}&limit=20", keys)
    marker_hits = [h for h in hits_of(sr) if isinstance(h, dict) and marker in str(h.get("content_text", ""))]
    expect(s == 200 and any(h.get("id") == memory_id for h in marker_hits),
           f"pre-cleanup marker search finds record (got {s})")
    log(f"marker-carrying hits: {[str(h.get('id'))[:8] for h in marker_hits]}")

    s, d, _ = call("delete_owner_attempt", "sentinel", "DELETE",
                   f"/v1/memories/{memory_id}?hard=true", keys)
    expect(s == 403, f"owner hard-delete of UNIVERSAL refused 403 by design (got {s})")
    s, d, _ = call("delete_hard_service", "memora", "DELETE",
                   f"/v1/memories/{memory_id}?hard=true", keys)
    expect(s == 200 and d.get("status") == "hard_deleted",
           f"service-identity hard delete 200 hard_deleted (got {s} {json.dumps(d)[:200]})")
    s, r, _ = call("get_after_delete_owner", "sentinel", "GET", f"/v1/memories/{memory_id}", keys)
    expect(s == 404, f"GET-after-delete owner 404 (got {s})")
    s, r, _ = call("get_after_delete_futuris", "futuris", "GET", f"/v1/memories/{memory_id}", keys)
    expect(s == 404, f"GET-after-delete futuris 404 (got {s})")
    s, sr, _ = call("search_after_delete", "futuris", "GET",
                    f"/v1/memories/search?q={q}&limit=20", keys)
    bad = [h for h in hits_of(sr) if h.get("id") == memory_id or marker in str(h.get("content_text", ""))]
    expect(s == 200 and not bad, f"post-delete marker search clean (got {s}, bad={len(bad)})")

    s, a, _ = call("audit_after_delete", "memora", "GET", "/audit?limit=100", keys)
    rows = hits_of(a)
    hd = [x for x in rows if isinstance(x, dict)
          and (x.get("action") == "MEMORY_HARD_DELETED"
               or memory_id in json.dumps(x.get("details", {})))]
    expect(s == 200 and len(hd) >= 1, f"MEMORY_HARD_DELETED audit row present (got {s}, {len(hd)})")
    for x in hd[:3]:
        log(f"hard-delete audit: ts={x.get('timestamp')} action={x.get('action')} actor={x.get('actor_id')}")

    s, sr, _ = call("derived_search", "memora", "GET",
                    f"/v1/memories/search?q={q}&limit=20", keys)
    derived = []
    for h in hits_of(sr):
        if not isinstance(h, dict) or h.get("id") == memory_id:
            continue
        if marker not in str(h.get("content_text", "")):
            continue
        s2, rec, _ = call(f"derived_get_{str(h.get('id'))[:8]}",
                          "memora", "GET", f"/v1/memories/{h.get('id')}", keys)
        prov = (rec.get("provenance") or {}) if isinstance(rec, dict) else {}
        derived.append({"id": h.get("id"), "provenance_task": prov.get("task"),
                        "source": rec.get("source") if isinstance(rec, dict) else None})
    log(f"derived marker-carrying records: {derived}")
    expect(not derived, f"zero derived {TASK} records (got {len(derived)})")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": memory_id, "steps": _steps,
                   "checks": _results, "derived": derived}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_results)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
