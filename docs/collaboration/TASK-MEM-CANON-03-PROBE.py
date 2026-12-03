#!/usr/bin/env python3
"""TASK-MEM-CANON-03 live-proof leg (Memora automatic learning promotion),
ON Oracle Server 1. Written fresh this run (Muse 17, 01:00 IST Dec 4).

Proves, against the live Memora service on 127.0.0.1:8002:
  AC-01 eligible learning auto-promotes to the correct higher-scope section
        (PRIVATE -> SHARED on sweep 1, SHARED -> UNIVERSAL on sweep 2);
  AC-02 ineligible/private records stay in scope (control: zero need);
  AC-03 failed-experiment lessons preserved with matching provenance
        (SHARED move keeps provenance; UNIVERSAL step creates a dual copy,
        original stays SHARED, copy carries promoted_from_memory_id and a
        re-signed signature so search finds it).

Mechanism (verified first-hand from deployed core/memory/promotion.py):
  - POST /v1/promotion/need records cross-agent need (audit row);
    owner's own needs are ignored (owner_need_ignored).
  - POST /v1/promotion/sweep runs as the memora service identity only.
  - PRIVATE -> SHARED: >= 2 distinct non-owner agents, >= 3 needs total.
  - SHARED -> UNIVERSAL: >= 4 distinct, >= 8 total, >= 2 outside the
    SHARED allow-list. One rung per memory per sweep.
  - Failed-experiment lessons: UNIVERSAL step creates a UNIVERSAL copy,
    original never moves (promoted_dual_copy).

Need plan (proven agents only; extras attempted opportunistically):
  round 1: friday x2, intelx x1  -> 2 distinct / 3 total -> SHARED.
  round 2: futuris x2, memora x1, friday x1, intelx x1 (+ cortex/forge/
    stratex/vyralx x1 each if they resolve) -> total >= 8, distinct >= 4,
    outside {futuris, memora, ...} >= 2 -> UNIVERSAL.
Control gets zero needs (plus one owner-need probe expecting ignored).

Per-agent keys are loaded server-side from Memora's own EnvironmentFile
in-process; key VALUES are never printed, logged, or copied off the
server (names/presence only). Full per-step responses go to
/tmp/m17memcanon03_cycle.json; stdout carries only PASS/FAIL lines,
status codes, ids, scopes, and latencies. No cleanup in this script:
hard-delete runs as a separate step after the read-back is reviewed.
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
OUT_PATH = "/tmp/m17memcanon03_cycle.json"
TASK = "TASK-MEM-CANON-03"

AGENT_KEY_VARS = {
    "sentinel": "SENTINEL_API_KEY",
    "friday": "FRIDAY_API_KEY",
    "intelx": "INTELX_API_KEY",
    "futuris": "FUTURIS_API_KEY",
    "memora": "MEMORA_API_KEY",
    "cortex": "CORTEX_API_KEY",
    "forge": "FORGE_API_KEY",
    "stratex": "STRATEX_API_KEY",
    "vyralx": "VYRALX_API_KEY",
    "inference": "INFERENCE_API_KEY",
    "gemini": "GEMINI_API_KEY",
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
               "X-Access-Purpose": f"{TASK} live proof"}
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


def audit_rows_for(parsed, memory_id, action=None):
    rows = parsed if isinstance(parsed, list) else (
        parsed.get("results", []) if isinstance(parsed, dict) else [])
    out = []
    for x in rows:
        if not isinstance(x, dict):
            continue
        if x.get("memory_id") != memory_id:
            continue
        if action and x.get("action") != action:
            continue
        out.append(x)
    return out


def write_record(keys, marker, phrase, content, provenance, tag):
    idem = f"mem-canon-03-{marker}"
    s, w, _ = call(f"write_{tag}", "sentinel", "POST", "/v1/memories", keys, {
        "agent_id": "sentinel", "content_text": content, "scope": "PRIVATE",
        "memory_type": "episodic",
        "idempotency_key": idem, "source": TASK, "task_id": TASK,
        "provenance": provenance,
    })
    expect(s == 201, f"write {tag} PRIVATE 201 (got {s})")
    expect(not (w.get("is_duplicate") if isinstance(w, dict) else None),
           f"write {tag} created NEW record (is_duplicate falsy)")
    mem_id = w.get("id") if isinstance(w, dict) else None
    if not mem_id:
        log(f"FAIL no memory id for {tag}: {json.dumps(w)[:400]}")
        return None
    log(f"{tag.upper()}_ID={mem_id}")
    s, r, _ = call(f"read_{tag}_owner", "sentinel", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"owner read {tag} 200 PRIVATE (got {s})")
    s, r, _ = call(f"read_{tag}_nonowner", "friday", "GET", f"/v1/memories/{mem_id}", keys)
    expect(s == 404, f"non-owner read {tag} 404 at PRIVATE (got {s})")
    return mem_id


def record_need(keys, agent, mem_id, tag):
    s, p, _ = call(f"need_{tag}_{agent}", agent, "POST", "/v1/promotion/need", keys, {
        "memory_id": mem_id, "reason": f"{TASK}: {agent} needs this lesson",
    })
    ok = s == 200 and isinstance(p, dict) and p.get("status") == "need_recorded"
    expect(ok, f"need {tag} by {agent} recorded (got {s} {json.dumps(p)[:120]})")
    return ok


def main():
    keys = load_keys(ENV_PATH)
    log(f"key names present: {sorted(keys.keys())}")
    for v in ("SENTINEL_API_KEY", "FRIDAY_API_KEY", "INTELX_API_KEY",
              "FUTURIS_API_KEY", "MEMORA_API_KEY"):
        if v not in keys:
            log(f"FAIL preflight: missing key var {v}")
            return 1

    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M")
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    base_marker = f"MEMCANON03-{stamp}-{rand}"
    log(f"BASE_MARKER={base_marker}")

    # 0. Health (no auth)
    s, health, _ = call("health", "memora", "GET", "/health", keys, auth=False)
    expect(s == 200, f"health 200 (got {s})")

    # 0b. Blast-radius baseline: recent need + promotion audit rows.
    s, needs0, _ = call("audit_needs_baseline", "memora", "GET",
                        "/audit?action=MEMORY_NEED_RECORDED&limit=100", keys)
    base_need_ids = {}
    if s == 200:
        rows = needs0 if isinstance(needs0, list) else needs0.get("results", [])
        for x in rows:
            if isinstance(x, dict) and x.get("memory_id"):
                base_need_ids[x["memory_id"]] = base_need_ids.get(x["memory_id"], 0) + 1
    log(f"baseline: {len(base_need_ids)} distinct memory_ids with need rows "
        f"(last 100): {json.dumps(base_need_ids)[:600]}")
    s, prom0, _ = call("audit_promotions_baseline", "memora", "GET",
                       "/audit?action=MEMORY_SCOPE_PROMOTED&limit=50", keys)
    base_prom_ids = set()
    if s == 200:
        rows = prom0 if isinstance(prom0, list) else prom0.get("results", [])
        for x in rows:
            if isinstance(x, dict) and x.get("memory_id"):
                base_prom_ids.add(x["memory_id"])
    log(f"baseline: {len(base_prom_ids)} distinct memory_ids with promotion rows (last 50)")

    # 1. Writes via the normal application path.
    target_content = (
        f"Learning from the Memora promotion code as deployed [{base_marker}-T]. "
        "An eligible PRIVATE memory moves to SHARED when at least two distinct "
        "non-owner agents record need and the total reaches three inside thirty "
        "days; the sweep then grants the needers shared access and writes an "
        "audit row carrying the evidence. Lookup words: copper heron ninety-one "
        "lantern. Test data for TASK-MEM-CANON-03; holds no personal data."
    )
    failed_content = (
        f"Failed experiment, lesson kept [{base_marker}-F]. Inlining a shell grep "
        "pattern containing backslash-s into a JSON argument string for the bridge "
        "client failed with JSONDecodeError, because backslash-s is not a valid "
        "JSON escape; the call never reached the server. Lesson: pass shell "
        "patterns through files and build JSON with a real encoder, never by "
        "string interpolation. Lookup words: amber vole seventy-two lantern. "
        "Test data for TASK-MEM-CANON-03; holds no personal data."
    )
    control_content = (
        f"Private control note for TASK-MEM-CANON-03 [{base_marker}-C]. This record "
        "carries no cross-agent need and no sharing grant; it must remain visible "
        "only to its owner through both promotion sweeps. Lookup words: violet "
        "otter fifty-five lantern. Test data; holds no personal data."
    )
    target_id = write_record(keys, base_marker + "-T", "copper heron ninety-one lantern",
                             target_content,
                             {"test_data": True, "task": TASK, "run": "mem-canon-03",
                              "lesson_kind": "eligible_learning"}, "target")
    failed_id = write_record(keys, base_marker + "-F", "amber vole seventy-two lantern",
                             failed_content,
                             {"test_data": True, "task": TASK, "run": "mem-canon-03",
                              "failed_experiment": True, "experiment_outcome": "failed",
                              "lesson_type": "failed_experiment"}, "failed")
    control_id = write_record(keys, base_marker + "-C", "violet otter fifty-five lantern",
                              control_content,
                              {"test_data": True, "task": TASK, "run": "mem-canon-03",
                               "private": True, "visibility": "private",
                               "lesson_kind": "ineligible_control"}, "control")
    if not (target_id and failed_id and control_id):
        with open(OUT_PATH, "w") as f:
            json.dump({"marker": base_marker, "steps": _steps, "checks": _results}, f, indent=2, default=str)
        return 1

    # 1b. Owner-need is a no-op (control check on the need path).
    s, p, _ = call("need_control_owner", "sentinel", "POST", "/v1/promotion/need", keys, {
        "memory_id": control_id, "reason": f"{TASK}: owner need probe",
    })
    expect(s == 200 and isinstance(p, dict) and p.get("status") == "owner_need_ignored",
           f"owner need on control ignored (got {s} {json.dumps(p)[:120]})")

    # 2. Round-1 needs: friday x2, intelx x1 on target + failed (2 distinct / 3 total).
    for mem_id, tag in ((target_id, "target"), (failed_id, "failed")):
        record_need(keys, "friday", mem_id, f"r1_{tag}")
        record_need(keys, "friday", mem_id, f"r1b_{tag}")
        record_need(keys, "intelx", mem_id, f"r1_{tag}")

    # 3. Sweep 1 (memora service identity).
    s, sw1, _ = call("sweep1", "memora", "POST", "/v1/promotion/sweep", keys,
                     {"window_days": 30})
    expect(s == 200 and isinstance(sw1, dict), f"sweep 1 200 (got {s})")
    promos1 = sw1.get("promotions", []) if isinstance(sw1, dict) else []
    log(f"sweep1 count={sw1.get('count') if isinstance(sw1, dict) else '?'}")
    for pr in promos1:
        log(f"sweep1 promotion: {json.dumps(pr)[:400]}")
    by_id1 = {p.get("memory_id"): p for p in promos1 if isinstance(p, dict)}
    expect(target_id in by_id1 and by_id1[target_id].get("to_scope") == "SHARED",
           "sweep 1 promoted target to SHARED")
    expect(failed_id in by_id1 and by_id1[failed_id].get("to_scope") == "SHARED",
           "sweep 1 promoted failed lesson to SHARED")
    expect(control_id not in by_id1, "sweep 1 did NOT promote control")
    others1 = [mid for mid in by_id1 if mid not in (target_id, failed_id, control_id)]
    log(f"sweep1 other promotions (blast radius): {others1}")

    # 4. Verify after sweep 1.
    s, r, _ = call("read_target_s1", "sentinel", "GET", f"/v1/memories/{target_id}", keys)
    expect(s == 200 and r.get("scope") == "SHARED",
           f"target read 200 SHARED after sweep 1 (got {s})")
    for agent in ("friday", "intelx"):
        s, r, _ = call(f"read_target_s1_{agent}", agent, "GET", f"/v1/memories/{target_id}", keys)
        expect(s == 200 and r.get("scope") == "SHARED",
               f"needer {agent} read target 200 SHARED (got {s})")
    s, r, _ = call("read_target_s1_outsider", "futuris", "GET", f"/v1/memories/{target_id}", keys)
    expect(s == 404, f"outsider futuris read target 404 at SHARED (got {s})")
    s, r, _ = call("read_failed_s1", "sentinel", "GET", f"/v1/memories/{failed_id}", keys)
    expect(s == 200 and r.get("scope") == "SHARED",
           f"failed lesson read 200 SHARED after sweep 1 (got {s})")
    if isinstance(r, dict):
        prov = r.get("provenance") or {}
        expect(prov.get("failed_experiment") is True
               and str(prov.get("experiment_outcome")) == "failed"
               and str(prov.get("lesson_type")) == "failed_experiment",
               "failed lesson provenance preserved exactly after SHARED move")
        expect(r.get("content_text") == failed_content,
               "failed lesson content identical after SHARED move")
    s, r, _ = call("read_control_s1", "sentinel", "GET", f"/v1/memories/{control_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"control read 200 still PRIVATE after sweep 1 (got {s})")
    s, r, _ = call("read_control_s1_outsider", "futuris", "GET", f"/v1/memories/{control_id}", keys)
    expect(s == 404, f"outsider futuris read control 404 at PRIVATE (got {s})")
    # Audit: need rows + promotion rows for the three records.
    s, na, _ = call("audit_needs_after_s1", "memora", "GET",
                    "/audit?action=MEMORY_NEED_RECORDED&limit=100", keys)
    for mem_id, tag, want in ((target_id, "target", 3), (failed_id, "failed", 3),
                              (control_id, "control", 0)):
        rows = audit_rows_for(na, mem_id, "MEMORY_NEED_RECORDED") if s == 200 else []
        expect(len(rows) == want,
               f"need rows {tag} == {want} after sweep 1 (got {len(rows)})")
    s, pa, _ = call("audit_promotions_after_s1", "memora", "GET",
                    "/audit?action=MEMORY_SCOPE_PROMOTED&limit=100", keys)
    for mem_id, tag in ((target_id, "target"), (failed_id, "failed")):
        rows = audit_rows_for(pa, mem_id, "MEMORY_SCOPE_PROMOTED") if s == 200 else []
        mine = [x for x in rows if isinstance(x.get("details"), dict)
                and (x["details"].get("from_scope") == "PRIVATE"
                     and x["details"].get("to_scope") == "SHARED")]
        expect(len(mine) >= 1, f"promotion audit row {tag} PRIVATE->SHARED present")
        if mine:
            d = mine[0]["details"]
            expect(d.get("path") == "auto_repeated_need",
                   f"promotion path {tag} == auto_repeated_need (got {d.get('path')})")
            ev = d.get("evidence") or {}
            log(f"promotion evidence {tag}: distinct={ev.get('distinct_agents')} "
                f"total={ev.get('total_needs')} requesters={ev.get('requesting_agents')}")
    rows_c = audit_rows_for(pa, control_id, "MEMORY_SCOPE_PROMOTED") if s == 200 else []
    expect(len(rows_c) == 0, f"control has zero promotion rows (got {len(rows_c)})")

    # 5. Round-2 needs: futuris x2, memora x1, friday x1, intelx x1
    #    (+ opportunistic cortex/forge/stratex/vyralx/inference/gemini x1).
    #    Totals after round 2: >= 8 needs, >= 4 distinct, >= 2 outside the
    #    SHARED allow-list {friday, intelx}.
    for mem_id, tag in ((target_id, "target"), (failed_id, "failed")):
        record_need(keys, "futuris", mem_id, f"r2_{tag}")
        record_need(keys, "futuris", mem_id, f"r2b_{tag}")
        record_need(keys, "memora", mem_id, f"r2_{tag}")
        record_need(keys, "friday", mem_id, f"r2_{tag}")
        record_need(keys, "intelx", mem_id, f"r2_{tag}")
        for agent in ("cortex", "forge", "stratex", "vyralx", "inference", "gemini"):
            if AGENT_KEY_VARS[agent] not in keys:
                continue
            s, p, _ = call(f"need_r2_{tag}_{agent}", agent, "POST",
                           "/v1/promotion/need", keys,
                           {"memory_id": mem_id,
                            "reason": f"{TASK}: {agent} needs this lesson"})
            if s == 200 and isinstance(p, dict) and p.get("status") == "need_recorded":
                log(f"extra needer {agent} recorded need for {tag}")
            else:
                log(f"extra needer {agent} NOT usable for {tag} "
                    f"(got {s} {json.dumps(p)[:120]})")

    # 6. Sweep 2 (memora service identity).
    s, sw2, _ = call("sweep2", "memora", "POST", "/v1/promotion/sweep", keys,
                     {"window_days": 30})
    expect(s == 200 and isinstance(sw2, dict), f"sweep 2 200 (got {s})")
    promos2 = sw2.get("promotions", []) if isinstance(sw2, dict) else []
    log(f"sweep2 count={sw2.get('count') if isinstance(sw2, dict) else '?'}")
    for pr in promos2:
        log(f"sweep2 promotion: {json.dumps(pr)[:400]}")
    by_id2 = {p.get("memory_id"): p for p in promos2 if isinstance(p, dict)}
    expect(target_id in by_id2 and by_id2[target_id].get("to_scope") == "UNIVERSAL",
           "sweep 2 promoted target to UNIVERSAL")
    expect(failed_id in by_id2 and by_id2[failed_id].get("status") == "promoted_dual_copy",
           "sweep 2 dual-copied failed lesson to UNIVERSAL")
    copy_id = by_id2.get(failed_id, {}).get("universal_copy_id") if failed_id in by_id2 else None
    log(f"FAILED_COPY_ID={copy_id}")
    expect(control_id not in by_id2, "sweep 2 did NOT promote control")
    others2 = [mid for mid in by_id2 if mid not in (target_id, failed_id, control_id)]
    log(f"sweep2 other promotions (blast radius): {others2}")

    # 7. Verify after sweep 2.
    s, r, _ = call("read_target_s2", "sentinel", "GET", f"/v1/memories/{target_id}", keys)
    expect(s == 200 and r.get("scope") == "UNIVERSAL",
           f"target read 200 UNIVERSAL after sweep 2 (got {s})")
    for agent in ("futuris", "friday", "sentinel"):
        s, r, _ = call(f"read_target_s2_{agent}", agent, "GET", f"/v1/memories/{target_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL",
               f"{agent} read target 200 UNIVERSAL (got {s})")
    q = urllib.parse.quote("copper heron ninety-one lantern")
    s, sr, _ = call("search_target_s2", "futuris", "GET",
                    f"/v1/memories/search?q={q}&limit=50", keys)
    hit = find_in_search(sr, target_id) if s == 200 else None
    expect(s == 200 and hit is not None, f"search finds target UNIVERSAL for futuris (got {s})")
    if hit:
        log(f"search target UNIVERSAL: rank {hit[0] + 1}")
    # Failed lesson: original stays SHARED, provenance + content intact.
    s, r, _ = call("read_failed_s2", "sentinel", "GET", f"/v1/memories/{failed_id}", keys)
    expect(s == 200 and r.get("scope") == "SHARED",
           f"failed original read 200 still SHARED after sweep 2 (got {s})")
    if isinstance(r, dict):
        prov = r.get("provenance") or {}
        expect(prov.get("failed_experiment") is True
               and str(prov.get("experiment_outcome")) == "failed"
               and str(prov.get("lesson_type")) == "failed_experiment",
               "failed original provenance preserved exactly after sweep 2")
        expect(r.get("content_text") == failed_content,
               "failed original content identical after sweep 2")
    # Failed lesson: UNIVERSAL copy readable by all, matching provenance.
    if copy_id:
        s, r, _ = call("read_copy_s2", "futuris", "GET", f"/v1/memories/{copy_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL",
               f"failed copy read 200 UNIVERSAL for futuris (got {s})")
        if isinstance(r, dict):
            prov = r.get("provenance") or {}
            expect(prov.get("promoted_from_memory_id") == failed_id,
                   "copy provenance promoted_from_memory_id == original id")
            expect(prov.get("failed_experiment") is True
                   and str(prov.get("experiment_outcome")) == "failed",
                   "copy provenance keeps failed-experiment flags")
            expect(r.get("content_text") == failed_content,
                   "copy content identical to original")
            expect(r.get("content_hash") is not None,
                   "copy carries a content hash")
            log(f"copy owner={r.get('owner_id')} ns={r.get('namespace_id')}")
        q2 = urllib.parse.quote("amber vole seventy-two lantern")
        s, sr, _ = call("search_copy_s2", "futuris", "GET",
                        f"/v1/memories/search?q={q2}&limit=50", keys)
        hit = find_in_search(sr, copy_id) if s == 200 else None
        expect(s == 200 and hit is not None,
               f"search finds failed UNIVERSAL copy for futuris (got {s})")
        if hit:
            log(f"search failed copy UNIVERSAL: rank {hit[0] + 1}")
        s, r, _ = call("read_copy_s2_outsider2", "intelx", "GET", f"/v1/memories/{copy_id}", keys)
        expect(s == 200 and r.get("scope") == "UNIVERSAL",
               f"copy read 200 UNIVERSAL for intelx (got {s})")
    # Control: still PRIVATE after both sweeps.
    s, r, _ = call("read_control_s2", "sentinel", "GET", f"/v1/memories/{control_id}", keys)
    expect(s == 200 and r.get("scope") == "PRIVATE",
           f"control read 200 still PRIVATE after sweep 2 (got {s})")
    s, r, _ = call("read_control_s2_outsider", "futuris", "GET", f"/v1/memories/{control_id}", keys)
    expect(s == 404, f"outsider futuris read control 404 at PRIVATE (got {s})")
    # Audit: promotion rows for target (2 rungs) + failed dual row.
    s, pa2, _ = call("audit_promotions_after_s2", "memora", "GET",
                     "/audit?action=MEMORY_SCOPE_PROMOTED&limit=100", keys)
    if s == 200:
        trows = audit_rows_for(pa2, target_id, "MEMORY_SCOPE_PROMOTED")
        t_new = [x for x in trows if isinstance(x.get("details"), dict)
                 and x["details"].get("path") == "auto_repeated_need"]
        expect(len(t_new) >= 2, f"target has >= 2 auto promotion rows (got {len(t_new)})")
        frows = audit_rows_for(pa2, failed_id, "MEMORY_SCOPE_PROMOTED")
        dual = [x for x in frows if isinstance(x.get("details"), dict)
                and x["details"].get("failed_experiment_dual") is True]
        expect(len(dual) >= 1, f"failed lesson has dual-copy audit row (got {len(dual)})")
        if dual:
            d = dual[0]["details"]
            expect(d.get("universal_copy_id") == copy_id,
                   "dual audit row universal_copy_id matches copy")
            ev = d.get("evidence") or {}
            log(f"dual evidence: distinct={ev.get('distinct_agents')} "
                f"total={ev.get('total_needs')} outside={ev.get('outside_agents')}")
        crows = audit_rows_for(pa2, control_id, "MEMORY_SCOPE_PROMOTED")
        expect(len(crows) == 0, f"control still zero promotion rows (got {len(crows)})")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": base_marker, "target_id": target_id,
                   "failed_id": failed_id, "control_id": control_id,
                   "copy_id": copy_id, "steps": _steps, "checks": _results},
                  f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY marker={base_marker} target={target_id} failed={failed_id} "
        f"control={control_id} copy={copy_id} checks {npass}/{len(_results)} "
        f"{'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
