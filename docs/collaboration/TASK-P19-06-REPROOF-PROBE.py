#!/usr/bin/env python3
"""TASK-P19-06 re-proof probe (Muse TP1, 2026-12-07).

Replays run 5 against the live FRIDAY dispatch bus (FRIDAY-Server :10000)
with a FRESH trace id: baseline reads, four timed dispatches (IntelX
research -> Memora store -> Memora recall -> Inference reason), after-state
reads. Hop 2/4 payloads are built from the live hop 1/3 results, not
hardcoded. Receipts saved to /tmp/p1906r_hop1..4.json on FRIDAY-Server.

Run from FRIDAY-Server (server 3), where the live FRIDAY.service runs.
No mock, no fixture, no bypass. No credential is read, printed, logged,
or stored. Trace id: p1906-reproof-20261206T2200Z.
"""
import json
import sys
import time
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:10000"
TRACE = "p1906-reproof-20261206T2200Z"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=20) as r:
        return json.loads(r.read())


def post(agent, action, payload, timeout_sec=60):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{BASE}/api/v1/dispatch/send?agent={agent}&action={action}",
        data=body, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout_sec) as r:
        raw = r.read()
        return json.loads(raw), time.time() - t0, r.status


def save(name, obj):
    with open(f"/tmp/p1906r_{name}.json", "w") as f:
        json.dump(obj, f, indent=2)


def main():
    print("trace", TRACE, flush=True)
    print("baseline agents:", json.dumps(get("/api/v1/dispatch/agents"))[:400], flush=True)
    print("baseline records:", json.dumps(get("/api/v1/dispatch/records/report")), flush=True)

    hop1, wall1, http1 = post("IntelX", "research_live", {
        "topic": "PostgreSQL 18 release version release date key "
                 "performance improvements",
    }, timeout_sec=115)
    save("hop1", hop1)
    print(f"hop1 {hop1.get('task_id')} {hop1.get('status')} "
          f"latency_ms={hop1.get('latency_ms')} wall={wall1:.2f}s http={http1}", flush=True)
    print("hop1 excerpt:", json.dumps(hop1)[:800], flush=True)

    hop1_excerpt = json.dumps(hop1)[:600]
    hop2, wall2, http2 = post("Memora", "store", {
        "content": f"TASK-P19-06 RE-PROOF trace {TRACE} hop 1 OBSERVATION: "
                   f"IntelX research_live {hop1.get('status')} "
                   f"{hop1.get('task_id')}, {hop1.get('latency_ms')}ms. "
                   f"Live result excerpt: {hop1_excerpt}",
        "memory_type": "observation",
        "namespace": "memora://friday/general",
        "tags": ["TASK-P19-06", TRACE, "intelx", "dispatch-bus", "reproof"],
    })
    save("hop2", hop2)
    print(f"hop2 {hop2.get('task_id')} {hop2.get('status')} "
          f"latency_ms={hop2.get('latency_ms')} wall={wall2:.2f}s http={http2}", flush=True)
    print("hop2 excerpt:", json.dumps(hop2)[:800], flush=True)

    hop3, wall3, http3 = post("Memora", "query", {
        "query": f"PostgreSQL 18 {TRACE}", "limit": 3,
    })
    save("hop3", hop3)
    print(f"hop3 {hop3.get('task_id')} {hop3.get('status')} "
          f"latency_ms={hop3.get('latency_ms')} wall={wall3:.2f}s http={http3}", flush=True)
    print("hop3 excerpt:", json.dumps(hop3)[:1200], flush=True)

    hop3_excerpt = json.dumps(hop3)[:900]
    hop4, wall4, http4 = post("Inference", "reason", {
        "prompt": f"TASK-P19-06 RE-PROOF trace {TRACE}. Facts recalled from "
                  f"Memora for query 'PostgreSQL 18 {TRACE}': {hop3_excerpt} "
                  "All four hops: IntelX research, Memora store, Memora "
                  "recall, now Inference reason. In 1-2 sentences, max 40 "
                  "words, verdict: is upgrading Memora's Postgres to "
                  "version 18 worth it for our fleet?",
    })
    save("hop4", hop4)
    print(f"hop4 {hop4.get('task_id')} {hop4.get('status')} "
          f"latency_ms={hop4.get('latency_ms')} wall={wall4:.2f}s http={http4}", flush=True)
    print("hop4 excerpt:", json.dumps(hop4)[:1200], flush=True)

    print("after agents:", json.dumps(get("/api/v1/dispatch/agents"))[:400], flush=True)
    print("after records:", json.dumps(get("/api/v1/dispatch/records/report")), flush=True)
    ok = all(h.get("status") == "completed" for h in (hop1, hop2, hop3, hop4))
    print("RESULT", "4/4 COMPLETED" if ok else "PARTIAL/FAILED", flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
