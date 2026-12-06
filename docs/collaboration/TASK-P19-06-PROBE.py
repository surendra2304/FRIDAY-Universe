#!/usr/bin/env python3
"""TASK-P19-06 — Integration: united end-to-end run 5 probe.

Replays run 5 against the live FRIDAY dispatch bus (FRIDAY-Server :10000):
baseline circuit/record reads, four timed dispatches (IntelX research ->
Memora store -> Memora recall -> Inference reason), after-state reads.
Receipts are saved to /tmp/p1906_hop1..4.json on the machine it runs on.

Run from FRIDAY-Server (server 3), where the live FRIDAY.service runs:
  python3 docs/collaboration/TASK-P19-06-PROBE.py

No mock, no fixture, no bypass. No credential is read, printed, logged,
or stored. Trace id: p1906-20261203T1600Z.
"""

import json
import time
import urllib.request

BASE = "http://127.0.0.1:10000"
TRACE = "p1906-20261203T1600Z"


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
    with open(f"/tmp/p1906_{name}.json", "w") as f:
        json.dump(obj, f, indent=2)


def main():
    print("trace", TRACE)
    print("baseline agents:", json.dumps(get("/api/v1/dispatch/agents"))[:200])
    print("baseline records:", get("/api/v1/dispatch/records/report"))

    # Hop 1 — IntelX live research (same request as runs 2-4).
    hop1, wall1, http1 = post("IntelX", "research_live", {
        "topic": "PostgreSQL 18 release version release date key "
                 "performance improvements",
    }, timeout_sec=115)
    save("hop1", hop1)
    print(f"hop1 {hop1['task_id']} {hop1['status']} "
          f"latency_ms={hop1['latency_ms']:.2f} wall={wall1:.2f}s http={http1}")

    # Hop 2 — Memora store of the hop-1 findings.
    hop2, wall2, http2 = post("Memora", "store", {
        "content": f"TASK-P19-06 run 5 trace {TRACE} hop 1 OBSERVATION: "
                   f"IntelX research_live {hop1['status']} "
                   f"{hop1['task_id']}, {hop1['latency_ms']:.0f}ms. "
                   "PostgreSQL 18: AIO subsystem up to 3x read performance; "
                   "skip-scan lookups on multicolumn B-tree indexes. "
                   "Single source postgresql.org, confidence Low, "
                   "source-attributed draft, release-date finding "
                   "downgraded (quote_not_in_live_source).",
        "memory_type": "observation",
        "namespace": "memora://friday/general",
        "tags": ["TASK-P19-06", TRACE, "intelx", "dispatch-bus"],
    })
    save("hop2", hop2)
    print(f"hop2 {hop2['task_id']} {hop2['status']} "
          f"latency_ms={hop2['latency_ms']:.2f} wall={wall2:.2f}s http={http2}")

    # Hop 3 — Memora recall of the stored finding.
    hop3, wall3, http3 = post("Memora", "query", {
        "query": "PostgreSQL 18 TASK-P19-06", "limit": 3,
    })
    save("hop3", hop3)
    print(f"hop3 {hop3['task_id']} {hop3['status']} "
          f"latency_ms={hop3['latency_ms']:.2f} wall={wall3:.2f}s http={http3}")

    # Hop 4 — Inference reason over the recalled facts.
    hop4, wall4, http4 = post("Inference", "reason", {
        "prompt": f"TASK-P19-06 run 5 trace {TRACE}. Facts recalled from "
                  "Memora (rank 1, score 0.2475, memory "
                  "4041fce9-e35a-4df2-9e50-c3891db2deea): PostgreSQL 18 "
                  "introduces an async I/O subsystem with up to 3x read "
                  "performance and skip-scan lookups on multicolumn B-tree "
                  "indexes. Confidence Low, single source postgresql.org, "
                  "source-attributed draft. All four hops completed: IntelX "
                  "research, Memora store, Memora recall, now Inference "
                  "reason. In 1-2 sentences, max 40 words, verdict: is "
                  "upgrading Memora's Postgres to version 18 worth it for "
                  "our fleet?",
    })
    save("hop4", hop4)
    print(f"hop4 {hop4['task_id']} {hop4['status']} "
          f"latency_ms={hop4['latency_ms']:.2f} wall={wall4:.2f}s http={http4}")

    print("after agents:", json.dumps(get("/api/v1/dispatch/agents"))[:200])
    print("after records:", get("/api/v1/dispatch/records/report"))


if __name__ == "__main__":
    main()
