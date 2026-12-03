#!/usr/bin/env python3
"""TASK-MEM-CANON-01 production-verification cycle (Memora three-section canon proof), ON Oracle Server 1.

One real write/read/promotion cycle across PRIVATE / SHARED (inter-agent) /
UNIVERSAL against the live Memora service on 127.0.0.1:8002, with access
controls at every rung and fail-closed write controls. Per-agent keys are
loaded server-side from Memora's own EnvironmentFile
(/opt/friday_universe/Memora/.env) in-process; key VALUES are never printed,
logged, or copied off the server (names/presence only). Full per-step
responses go to /tmp/memcanon01_cycle.json; stdout carries only PASS/FAIL lines,
status codes, ids, scopes, and latencies.

Method lineage: MEM-024 run 3 (M1 ladder + controls), MEM-026 probe package
(payloads/thresholds), P14-05 run 5 (live-proven payload shape, 2026-11-30),
TASK-P22-516 cycle 4 (Muse 4, PR #3486 MERGED) — this script, adapted;
continuity priors + dedup check per the TASK-P22-137 run-16 lesson.
Board titles this slot "three-section persistence/isolation/promotion"
(Set 2 canon, CLAIMED muse_3; priors include the cycle-4 record).
The cycle below is fresh, with its own marker and record.
No promotion sweep is run (owner-judgement ladder only; zero blast radius
beyond this run's own synthetic records).
DEDUP LESSON (run 46 first attempt): its first execution deduped to the
run-45 record (is_duplicate=true, 40/49) because its content was only a
renumber of the run-45 wording; the clean re-run rewrote the sentences and
search phrase outright. This script does the same outright rewrite (new
sentences, new phrase) so semantic dedup cannot resolve to the cycle-4
record. Exactly one cycle; if it dedups, the incident is disclosed, not
re-run silently.
"""
import json
import os
import random
import string
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/memcanon01_cycle.json"
TASK = "TASK-MEM-CANON-01"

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


def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} three-section persistence/promotion canon proof"}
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
    marker = f"MEMCANON01-{stamp}-{rand}"
    phrase = "violet anchor twenty-three harbor"
    content = (
        f"Canon proof pass [{marker}]. A brand-new note composed to check "
        "that Memora's three visibility tiers still hold live: kept by its "
        "author alone to begin with, then shared with two named peers, "
        "then opened to every agent. "
        f"Search words: {phrase}. Contains no personal data; please ignore."
    )
    idem = f"mem-canon-01-proof-{marker}"
    log(f"MARKER={marker}")

    # 0. Health (no auth)
    s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200, f"health 200 (got {s})")
    log(f"health body: {json.dumps(health)[:300]}")
    # 0b. Continuity priors: latest completed cycles still recall UNIVERSAL
    for label, pid in (
        ("MEM-053", "ca019bd3-7f47-4b37-81db-fc80f72ebc90"),
        ("P22-133", "feea5d5e-70c7-45c6-abe0-2a8ce425438c"),
        ("P22-137", "f9b330b7-521f-4739-a9ad-f77f72f938fc"),
        ("P22-177", "8c23e252-701c-4cdb-a728-4d3a0fb7255c"),
        ("P22-203", "1839048d-ffdb-4866-b864-9cccdf81e98e"),
        ("P22-199", "3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a"),
        ("P22-213", "67af1ea0-96fd-4ebb-b5e1-87857d9f07f5"),
        ("P22-223", "5fb59a55-ccf0-43f5-905e-cac3ca2c72ff"),
        ("P22-229", "31fc770e-b4fe-4c68-8467-24f4c614c857"),
        ("P22-236", "1214cba9-359f-466c-86ff-00fc9404297f"),
        ("P22-245", "c37324e9-944d-4a11-8065-1c2a3e03e785"),
        ("P22-261", "7463caf6-b900-4505-97de-7862a0c111de"),
        ("P22-265", "0de5cf92-8d08-429a-b771-4185ce5676dd"),
        ("P22-283", "f2690fd6-7915-43be-98ea-99fc4901612b"),
        ("P22-293", "d7db131a-5bcc-47cc-9515-3b4c69e0ab98"),
        ("P22-307", "9e5bf1df-d557-4ae9-819e-5e5aa1729043"),
        ("P22-311", "d746281d-7551-4960-9682-69fa029c940b"),
        ("P22-332", "bd698298-abfb-4486-8cc5-781a035bc039"),
        ("P22-344", "760a059a-cf33-4dc2-9747-2a69b6fbf0c4"),
        ("P22-358", "dd457957-890f-456a-9d9a-779b276ec45a"),
        ("P22-323", "11b5aed4-03e4-4dc2-b0bd-bd795c7431e0"),
        ("P22-342", "1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef"),
        ("P22-366", "1d92c8f3-7d07-4385-9849-1a1abf03add2"),
        ("P22-390", "d0b6aadb-8684-49a0-8b4c-389e6ae24b23"),
        ("P22-395", "ce1bccc1-30ea-463a-b747-e575c59296f6"),
        ("P22-407", "7df7782d-0366-4bab-821e-ca696ceeb7c7"),
        ("P22-411", "1c70b531-2acd-4ebf-a104-4be738ca39cc"),
        ("P22-418", "c18c629e-77c2-4305-a80b-0e3ea874e094"),
        ("P22-421", "dc7de2f0-7a29-4acd-8a7d-709282bbc544"),
        ("P22-438", "ac47c352-9dcc-4b37-adef-cfac43e4992f"),
        ("P22-452", "091173c0-8db1-47c1-9e59-26583a5bc3d1"),
        ("P22-466", "00c4d54a-0462-418f-9ab7-317236e0923e"),
        ("P22-468", "3d38e11e-bc92-4a77-9a01-4323e2f0f0f1"),
        ("P22-478", "e57b358b-724d-4972-a3ab-f447b871d1c9"),
        ("P22-508", "c744889a-eabe-4eef-ae11-6d6cf281c21b"),
        ("P22-516", "0c9ca666-fd27-45ff-ac29-a029725309bd"),
    ):
        s, r, _ = call(f"prior_{label}", "memora", "GET", f"/v1/memories/{pid}", keys)
        expect(s == 200 and isinstance(r, dict) and r.get("scope") == "UNIVERSAL",
               f"prior {label} recall 200 UNIVERSAL (got {s})")

    # 1a. Fail-closed: no credentials (expect 401)
    s, p, _ = call("write_no_auth", "sentinel", "POST", "/v1/memories", keys, {
        "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem + "-noauth", "source": TASK, "task_id": TASK,
    }, auth=False)
    expect(s == 401, f"no-auth write 401 fail-closed (got {s})")

    # 1b. Fail-closed: sentinel key claiming another agent_id (expect 403)
    s, p, _ = call("write_cross_agent", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "friday", "content_text": content, "scope": "PRIVATE",
        "idempotency_key": idem + "-cross", "source": TASK, "task_id": TASK,
    })
    expect(s == 403, f"cross-agent write 403 fail-closed (got {s})")

    # 1c. Fail-closed: direct UNIVERSAL write (expect 403)
    s, p, _ = call("write_direct_universal", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "sentinel", "content_text": content, "scope": "UNIVERSAL",
        "idempotency_key": idem + "-univ", "source": TASK, "task_id": TASK,
    })
    expect(s == 403, f"direct UNIVERSAL write 403 (got {s})")

    # 2. Write PRIVATE as sentinel (owner)
    s, w, _ = call("write_private", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "sentinel", "content_text": content, "scope": "PRIVATE",
        "memory_type": "episodic",
        "idempotency_key": idem, "source": TASK, "task_id": TASK,
        "provenance": {"test_data": True, "task": TASK, "cycle": "canon-1"},
    })
    expect(s == 201, f"write PRIVATE 201 (got {s})")
    expect(not (w.get("is_duplicate") if isinstance(w, dict) else None),
           "write created NEW record (is_duplicate falsy)")
    mem_id = w.get("id") if isinstance(w, dict) else None
    if not mem_id:
        log(f"FAIL no memory id: {json.dumps(w)[:500]}")
        with open(OUT_PATH, "w") as f:
            json.dump({"marker": marker, "steps": _steps, "checks": _results}, f, indent=2, default=str)
        return 1
    log(f"MEMORY_ID={mem_id}")
    log(f"write created={w.get('created_at')} namespace={w.get('namespace_id')} "
        f"owner={w.get('owner_id')} lifecycle={w.get('lifecycle')} duplicate={w.get('is_duplicate')}")

    # 3. PRIVATE rung: owner 200, non-owner 404
    s, r, _ = call("read_private_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"owner read 200 PRIVATE (got {s} {r.get('scope') if isinstance(r, dict) else ''})")
    s, r, _ = call("read_private_nonowner", "friday", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"non-owner read 404 at PRIVATE (got {s})")

    # 4. Promote PRIVATE -> SHARED (inter-agent: friday, intelx)
    s, p, t1 = call("promote_shared", "sentinel", "POST", "/v1/promotion/promote", keys, {
        "memory_id": mem_id, "target_scope": "SHARED",
        "shared_with": ["friday", "intelx"],
        "reason": f"{TASK} canon proof: promote to inter-agent section",
    })
    expect(s == 200 and isinstance(p, dict) and p.get("status") == "promoted"
           and p.get("scope") == "SHARED" and p.get("from_scope") == "PRIVATE",
           f"promote -> SHARED 200 promoted (got {s} {json.dumps(p)[:300]})")
    log(f"promote SHARED path={p.get('path') if isinstance(p, dict) else '?'} latency={t1} ms")

    # 5. SHARED rung: recipients 200, outsider 404, recipient search finds it
    for agent in ("friday", "intelx"):
        s, r, _ = call(f"read_shared_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 200 and r.get("scope") == "SHARED",
               f"recipient {agent} read 200 SHARED (got {s})")
    s, r, _ = call("read_shared_outsider", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"outsider futuris read 404 at SHARED (got {s})")
    q = urllib.parse.quote(phrase)
    s, sr, _ = call("search_shared_friday", "friday", "GET",
                    f"/v1/memories/search?q={q}&limit=50", keys)
    hit = find_in_search(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"search finds target for friday at SHARED (got {s})")
    if hit:
        log(f"search friday SHARED: rank {hit[0] + 1}, keyword_score {hit[1].get('keyword_score')}")

    # 6. Promote SHARED -> UNIVERSAL
    s, p, t2 = call("promote_universal", "sentinel", "POST", "/v1/promotion/promote", keys, {
        "memory_id": mem_id, "target_scope": "UNIVERSAL",
        "reason": f"{TASK} canon proof: promote to universal section",
    })
    expect(s == 200 and isinstance(p, dict) and p.get("status") == "promoted"
           and p.get("scope") == "UNIVERSAL" and p.get("from_scope") == "SHARED",
           f"promote -> UNIVERSAL 200 promoted (got {s} {json.dumps(p)[:300]})")
    log(f"promote UNIVERSAL path={p.get('path') if isinstance(p, dict) else '?'} latency={t2} ms")

    # 7. UNIVERSAL rung: former outsider 200, search finds it
    for agent in ("futuris", "friday", "sentinel"):
        s, r, _ = call(f"read_universal_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL",
               f"{agent} read 200 UNIVERSAL (got {s})")
    s, sr, _ = call("search_universal_futuris", "futuris", "GET",
                    f"/v1/memories/search?q={q}&limit=50", keys)
    hit = find_in_search(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"search finds target for futuris at UNIVERSAL (got {s})")
    if hit:
        log(f"search futuris UNIVERSAL: rank {hit[0] + 1}, keyword_score {hit[1].get('keyword_score')}")
    s, sr, _ = call("search_marker", "sentinel", "GET",
                    f"/v1/memories/search?q={marker}&limit=10", keys)
    hit = find_in_search(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"marker search finds target, id matches (got {s})")

    # 8. Audit: both promotion rows present
    s, a, _ = call("audit_promotions", "memora", "GET",
                   "/audit?action=MEMORY_SCOPE_PROMOTED&limit=50", keys)
    rows = a if isinstance(a, list) else (a.get("results", []) if isinstance(a, dict) else [])
    mine = [x for x in rows if isinstance(x, dict) and x.get("memory_id") == mem_id]
    expect(s == 200 and len(mine) >= 2, f"audit has both promotion rows (got {s}, {len(mine)} rows)")
    for x in mine:
        d = x.get("details", {}) if isinstance(x.get("details"), dict) else {}
        log(f"audit row: {d.get('from_scope')}->{d.get('to_scope')} path={d.get('path')}")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": mem_id, "idempotency_key": idem,
                   "phrase": phrase, "steps": _steps, "checks": _results}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={marker} memory_id={mem_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())


