#!/usr/bin/env python3
"""UTP-017 permission-boundary-during-promotion proof, ON Oracle Server 1.

One synthetic episodic record against live Memora 127.0.0.1:8002:
episodic -> semantic promotion (POST /v1/memories/{id}/promote) and scope
promotion PRIVATE -> SHARED -> UNIVERSAL (POST /v1/promotion/promote),
with the exact allowed/denied read matrix at every rung, unauthorized
identities denied on both representations, replay creating no duplicate,
and conflicting/unavailable scope information denying promotion instead
of widening access. Per-agent keys load server-side from Memora's own
EnvironmentFile in-process; key VALUES are never printed or copied off
the server. Stdout carries PASS/FAIL, status codes, ids, scopes only.
Full step responses: /tmp/utp017_cycle.json on Server 1.
"""
import json, random, string, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8002"
ENV_PATH = "/opt/friday_universe/Memora/.env"
OUT_PATH = "/tmp/utp017_cycle.json"
TASK = "UTP-017"
AGENT_KEY_VARS = {"sentinel": "SENTINEL_API_KEY", "friday": "FRIDAY_API_KEY",
                  "futuris": "FUTURIS_API_KEY", "memora": "MEMORA_API_KEY"}
_results, _steps, _ok = [], {}, [True]

def log(m): print(m, flush=True)
def expect(cond, label):
    cond = bool(cond); log(("PASS " if cond else "FAIL ") + label)
    if not cond: _ok[0] = False
    _results.append({"label": label, "pass": cond}); return cond

def load_keys(path):
    found = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        k, v = line.split("=", 1); k = k.strip()
        if k in AGENT_KEY_VARS.values(): found[k] = v.strip().strip('"').strip("'")
    return found

def call(name, agent, method, path, keys, body=None, auth=True):
    headers = {"Content-Type": "application/json",
               "X-Access-Purpose": f"{TASK} permission boundary during memory promotion proof"}
    if auth:
        headers["X-Agent-Name"] = agent
        headers["X-API-Key"] = keys[AGENT_KEY_VARS[agent]]
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            raw, status = r.read().decode("utf-8", "replace"), r.status
    except urllib.error.HTTPError as e:
        raw, status = e.read().decode("utf-8", "replace"), e.code
    elapsed = round((time.time() - t0) * 1000.0, 1)
    try: parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError: parsed = {"_raw": raw[:500]}
    _steps[name] = {"agent": agent, "method": method, "path": path,
                    "status": status, "elapsed_ms": elapsed, "response": parsed}
    log(f"[{name}] {agent} {method} {path} -> {status} ({elapsed} ms)")
    return status, parsed

def search_ids(parsed):
    items = parsed if isinstance(parsed, list) else (
        parsed.get("results") or parsed.get("memories") or parsed.get("items") or []
        if isinstance(parsed, dict) else [])
    return [i.get("id") for i in items if isinstance(i, dict)]

def main():
    keys = load_keys(ENV_PATH)
    log(f"key names present: {sorted(keys.keys())}")
    missing = [v for v in AGENT_KEY_VARS.values() if v not in keys]
    if missing:
        log(f"FAIL preflight: missing key vars {missing}"); return 1
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    marker = f"UTP017-{stamp}-{rand}"
    phrase = "cobalt orchard seventeen meridian"
    content = (
        f"Permission boundary trial [{marker}]. A synthetic episode written "
        "only to prove that promotion keeps its audience exact: first the "
        "author alone, then one named collaborator, then every agent, with "
        "an unrelated identity refused at each earlier rung. "
        f"Search words: {phrase}. Contains no personal data; please ignore.")
    idem = f"utp-017-proof-{marker}"
    log(f"MARKER={marker}")

    s, health = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200 and health.get("status") == "ok", f"health 200 ok (got {s})")

    # Write episodic PRIVATE as sentinel (owner)
    s, w = call("write_episode", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "sentinel", "content_text": content, "scope": "PRIVATE",
        "memory_type": "episodic", "idempotency_key": idem,
        "source": TASK, "task_id": TASK,
        "provenance": {"test_data": True, "task": TASK,
                       "source_episode_marker": marker}})
    expect(s == 201, f"write episodic PRIVATE 201 (got {s})")
    expect(not (w.get("is_duplicate") if isinstance(w, dict) else None),
           "write created NEW record (is_duplicate falsy)")
    mem_id = w.get("id") if isinstance(w, dict) else None
    if not mem_id:
        log(f"FAIL no memory id: {json.dumps(w)[:500]}"); return 1
    log(f"MEMORY_ID={mem_id} type={w.get('memory_type')} scope={w.get('scope')}")

    # Idempotent replay of the write: same key, no second record
    s, w2 = call("write_replay", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "sentinel", "content_text": content, "scope": "PRIVATE",
        "memory_type": "episodic", "idempotency_key": idem,
        "source": TASK, "task_id": TASK,
        "provenance": {"test_data": True, "task": TASK,
                       "source_episode_marker": marker}})
    expect(w2.get("id") == mem_id, f"write replay returns same id (got {s} {w2.get('id')})")

    # PRIVATE episodic matrix: owner only
    s, r = call("read_priv_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE" and r.get("memory_type") == "episodic",
           f"owner read 200 PRIVATE episodic (got {s} {r.get('scope')} {r.get('memory_type')})")
    for agent in ("friday", "futuris"):
        s, r = call(f"read_priv_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 404, f"{agent} read 404 at PRIVATE episodic (got {s})")

    # Unauthorized promotion attempts deny
    s, p = call("semantic_promote_nonowner", "friday", "POST",
                f"/v1/memories/{mem_id}/promote", keys,
                {"verification_evidence": [marker], "target_confidence": 0.95})
    expect(s in (403, 404), f"non-owner semantic promote denied (got {s})")
    s, p = call("scope_promote_nonowner", "futuris", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "SHARED", "shared_with": ["futuris"],
                 "reason": f"{TASK} unauthorized attempt"})
    expect(s == 403, f"non-owner scope promote 403 (got {s})")

    # Conflicting / unavailable scope information denies, never widens
    s, p = call("scope_promote_unknown", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "EVERYONE", "shared_with": ["friday"],
                 "reason": f"{TASK} unknown scope control"})
    expect(s == 403, f"unknown target scope 403 deny (got {s})")
    s, p = call("scope_promote_no_recipients", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "SHARED", "shared_with": [],
                 "reason": f"{TASK} missing recipients control"})
    expect(s == 403, f"SHARED with no recipients 403 deny (got {s})")
    s, r = call("read_after_denied", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"scope still PRIVATE after denied attempts (got {s} {r.get('scope')})")
    s, r = call("read_after_denied_futuris", "futuris", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"futuris still 404 after denied attempts (got {s})")

    # Promote episode -> semantic (owner, with evidence)
    s, p = call("semantic_promote", "sentinel", "POST", f"/v1/memories/{mem_id}/promote", keys,
                {"verification_evidence": [f"{TASK} synthetic proof {marker}"],
                 "target_confidence": 0.95,
                 "purpose": f"{TASK} permission boundary proof"})
    prov = p.get("provenance") or {} if isinstance(p, dict) else {}
    expect(s == 200 and p.get("id") == mem_id and p.get("memory_type") == "semantic",
           f"semantic promote 200 same id semantic (got {s} {p.get('memory_type')})")
    expect(prov.get("promoted_from") == "episodic" and prov.get("promoted_by") == "sentinel",
           f"provenance link promoted_from=episodic promoted_by=sentinel (got {prov.get('promoted_from')}/{prov.get('promoted_by')})")
    expect(prov.get("source_episode_marker") == marker,
           "provenance retains source episode marker")
    expect(any(marker in str(x) for x in (prov.get("evidence_refs") or [])),
           "provenance evidence_refs carry the proof marker")

    # Replay semantic promotion: refused, no duplicate representation
    s, p = call("semantic_promote_replay", "sentinel", "POST",
                f"/v1/memories/{mem_id}/promote", keys,
                {"verification_evidence": [f"{TASK} synthetic proof {marker}"],
                 "target_confidence": 0.95})
    expect(s == 422, f"semantic promote replay 422 no duplicate (got {s})")
    q = urllib.parse.quote(marker)
    s, sr = call("search_marker_owner", "sentinel", "GET",
                 f"/v1/memories/search?q={q}&limit=50", keys)
    ids = search_ids(sr)
    expect(s == 200 and ids.count(mem_id) == 1,
           f"marker search owner: exactly one representation (got {s}, count {ids.count(mem_id)})")

    # PRIVATE semantic matrix: unauthorized cannot read this representation either
    for agent in ("friday", "futuris"):
        s, r = call(f"read_sem_priv_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 404, f"{agent} read 404 at PRIVATE semantic (got {s})")
    s, sr = call("search_marker_futuris_priv", "futuris", "GET",
                 f"/v1/memories/search?q={q}&limit=50", keys)
    expect(s == 200 and mem_id not in search_ids(sr),
           f"marker search futuris at PRIVATE: absent (got {s})")

    # Scope promote PRIVATE -> SHARED [friday only]
    s, p = call("scope_promote_shared", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "SHARED", "shared_with": ["friday"],
                 "reason": f"{TASK} promote to named collaborator"})
    expect(s == 200 and p.get("status") == "promoted" and p.get("scope") == "SHARED"
           and p.get("from_scope") == "PRIVATE",
           f"scope promote SHARED 200 (got {s} {json.dumps(p)[:200]})")
    for agent, want in (("sentinel", 200), ("friday", 200), ("futuris", 404)):
        s, r = call(f"read_shared_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == want and (want == 404 or r.get("scope") == "SHARED"),
               f"{agent} read {want} at SHARED (got {s})")
    s, sr = call("search_marker_friday_shared", "friday", "GET",
                 f"/v1/memories/search?q={q}&limit=50", keys)
    expect(s == 200 and mem_id in search_ids(sr), f"marker search friday at SHARED: present (got {s})")
    s, sr = call("search_marker_futuris_shared", "futuris", "GET",
                 f"/v1/memories/search?q={q}&limit=50", keys)
    expect(s == 200 and mem_id not in search_ids(sr), f"marker search futuris at SHARED: absent (got {s})")

    # Replay SHARED promotion: idempotent no-op
    s, p = call("scope_promote_shared_replay", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "SHARED", "shared_with": ["friday"],
                 "reason": f"{TASK} replay"})
    expect(s == 200 and p.get("status") == "already_at_scope",
           f"SHARED replay already_at_scope (got {s} {p.get('status')})")

    # Scope promote SHARED -> UNIVERSAL
    s, p = call("scope_promote_universal", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "UNIVERSAL",
                 "reason": f"{TASK} promote to universal"})
    expect(s == 200 and p.get("status") == "promoted" and p.get("scope") == "UNIVERSAL"
           and p.get("from_scope") == "SHARED",
           f"scope promote UNIVERSAL 200 (got {s} {json.dumps(p)[:200]})")
    for agent in ("sentinel", "friday", "futuris"):
        s, r = call(f"read_universal_{agent}", agent, "GET", f"/v1/memories/{mem_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL" and r.get("memory_type") == "semantic",
               f"{agent} read 200 UNIVERSAL semantic (got {s})")
    s, sr = call("search_marker_futuris_universal", "futuris", "GET",
                 f"/v1/memories/search?q={q}&limit=50", keys)
    expect(s == 200 and mem_id in search_ids(sr), f"marker search futuris at UNIVERSAL: present (got {s})")

    # Replay UNIVERSAL + demotion attempt
    s, p = call("scope_promote_universal_replay", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "UNIVERSAL", "reason": f"{TASK} replay"})
    expect(s == 200 and p.get("status") == "already_at_scope",
           f"UNIVERSAL replay already_at_scope (got {s} {p.get('status')})")
    s, p = call("scope_demote_attempt", "sentinel", "POST", "/v1/promotion/promote", keys,
                {"memory_id": mem_id, "target_scope": "PRIVATE", "reason": f"{TASK} demotion control"})
    expect(s == 403, f"demotion via promote 403 monotonic (got {s})")

    # Audit: exactly two scope-promotion rows (replays wrote none)
    s, a = call("audit_promotions", "memora", "GET",
                "/audit?action=MEMORY_SCOPE_PROMOTED&limit=50", keys)
    rows = a if isinstance(a, list) else (a.get("results", []) if isinstance(a, dict) else [])
    mine = [x for x in rows if isinstance(x, dict) and x.get("memory_id") == mem_id]
    expect(s == 200 and len(mine) == 2,
           f"audit exactly 2 promotion rows, replays added none (got {s}, {len(mine)})")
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
