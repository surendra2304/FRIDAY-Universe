#!/usr/bin/env python3
"""TASK-P22-538 probe 1 (Memora leg), ON Oracle Server 1.

Creates ONE synthetic record (sentinel-owned), promotes PRIVATE -> SHARED
(friday) -> UNIVERSAL through the production promotion endpoint, verifies
cross-agent universal retrieval, and traces the two recall draws that
matter for drafting: the new gate's subject query ("p22-538 beacon
harbor") and the old generic full-sentence draw. Leaves the record alive
for probe 2 (the FRIDAY /api/chat drafting leg). Cleanup is probe 3.

Idempotent under bridge retries: the marker is persisted to
/tmp/p22538_marker.txt on first run and reused afterwards; the write
carries a stable idempotency key. Per-agent keys are loaded server-side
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
OUT_PATH = "/tmp/p22538_cycle.json"
MARKER_PATH = "/tmp/p22538_marker.txt"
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


def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} drafting recall proof"}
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

    try:
        with open(MARKER_PATH) as f:
            marker = f.read().strip()
        log(f"MARKER reused: {marker}")
    except OSError:
        now = datetime.now(timezone.utc)
        stamp = now.strftime("%Y%m%d-%H%M")
        rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
        marker = f"P22538-{stamp}-{rand}"
        with open(MARKER_PATH, "w") as f:
            f.write(marker)
        log(f"MARKER minted: {marker}")
    absent_marker = "P22538-ABSENT-" + marker.rsplit("-", 1)[-1] + "zz"
    content = (
        f"P22-538 verification beacon note [{marker}]. "
        "Remember the P22-538 beacon harbor: cobalt fern seven. "
        "Remember the P22-538 beacon code word: saffron ledger. "
        "This synthetic universal memory exists only for the TASK-P22-538 "
        "drafting-recall proof; safe to ignore."
    )
    idem = f"p22-538-{marker}"

    s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200, f"health 200 (got {s})")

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

    s, r, _ = call("read_private_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE", f"owner read 200 PRIVATE (got {s})")
    s, r, _ = call("read_private_friday", "friday", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"friday read 404 at PRIVATE (got {s})")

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

    s, r, _ = call("universal_get_futuris", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "UNIVERSAL", f"futuris GET 200 UNIVERSAL (got {s})")
    expect(r.get("id") == mem_id, "identity: id matches")
    expect(marker in str(r.get("content_text", "")), "content: marker present")
    expect("cobalt fern seven" in str(r.get("content_text", "")), "content: harbor fact present")
    prov = r.get("provenance") or {}
    expect(prov.get("created_by") == "sentinel", f"provenance created_by sentinel (got {prov.get('created_by')})")
    expect(prov.get("task") == TASK, f"provenance task (got {prov.get('task')})")
    recomputed = hashlib.sha256(str(r.get("content_text", "")).encode()).hexdigest()
    expect(prov.get("content_sha256") == recomputed,
           f"provenance content_sha256 recomputes (filed {str(prov.get('content_sha256'))[:16]} recomputed {recomputed[:16]})")

    # The drafting gate's subject draw (what P22-538 issues before email
    # routing) vs the old generic full-sentence draw.
    q_subj = urllib.parse.quote("p22-538 beacon harbor")
    s, sr, _ = call("drafting_subject_search_friday", "friday", "GET",
                    f"/v1/memories/search?q={q_subj}&limit=10&min_score=0", keys)
    hit = find_hit(sr, mem_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"drafting subject search finds record for friday (got {s})")
    if hit:
        log(f"drafting subject search: rank {hit[0] + 1}, keyword_score {hit[1].get('keyword_score')}, "
            f"final_score {hit[1].get('final_score')}, match_reasons {hit[1].get('match_reasons')}")
    q_full = urllib.parse.quote(
        "Draft a one-line status update for the team naming the P22-538 beacon harbor.")
    s, sr, _ = call("generic_full_sentence_search_friday", "friday", "GET",
                    f"/v1/memories/search?q={q_full}&limit=5&min_score=0", keys)
    hit = find_hit(sr, mem_id) if s == 200 else None
    log(f"generic full-sentence search: found={hit is not None} rank={(hit[0] + 1) if hit else None} "
        f"n_hits={len(hits_of(sr))}")
    if hit:
        log(f"generic search hit: keyword_score {hit[1].get('keyword_score')}, "
            f"final_score {hit[1].get('final_score')}, match_reasons {hit[1].get('match_reasons')}")

    qa = urllib.parse.quote(absent_marker)
    s, sr, _ = call("absent_marker_search", "futuris", "GET",
                    f"/v1/memories/search?q={qa}&limit=10", keys)
    bad = [h for h in hits_of(sr) if absent_marker in str(h.get("content_text", ""))]
    expect(s == 200 and not bad, f"absent-marker search returns no hit carrying the absent fact (got {s}, bad={len(bad)})")
    q99 = urllib.parse.quote("p22-999 beacon harbor")
    s, sr, _ = call("absent_subject_search", "friday", "GET",
                    f"/v1/memories/search?q={q99}&limit=10&min_score=0", keys)
    bad = [h for h in hits_of(sr) if "P22-999" in str(h.get("content_text", ""))]
    expect(s == 200 and not bad, f"P22-999 search returns no hit carrying P22-999 (got {s}, bad={len(bad)})")
    log(f"P22-999 search: n_hits={len(hits_of(sr))} ids={[str(h.get('id'))[:8] for h in hits_of(sr)[:5]]}")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "absent_marker": absent_marker, "memory_id": mem_id,
                   "idempotency_key": idem, "steps": _steps, "checks": _results}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={marker} absent={absent_marker} memory_id={mem_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
