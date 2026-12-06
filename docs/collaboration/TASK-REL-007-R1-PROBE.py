"""TASK-REL-007-R1 probe — re-prove the Track B specialist endpoints (read-only).

Run on each host via the FRIDAY bridge `run_shell` (server 4 = Stratex-Server,
server 6 = IntelX-Server). API keys are read from the services' own `.env`
files inside this process and are NEVER printed, logged, or written out.

  server 4: python3 TASK-REL-007-R1-PROBE.py stratex
  server 6: python3 TASK-REL-007-R1-PROBE.py futuris
  server 6: python3 TASK-REL-007-R1-PROBE.py intelx

Expected (board canonical claim):
  Stratex  GET  /v1/friday/supervision/status -> 200, real payload
  Futuris  POST /v1/friday/forecast           -> 201, parseable forecast
  IntelX   POST /v1/task/execute (research_live) -> 200, findings >= 1,
           sources >= 1, non-empty brief
  Unauthenticated calls -> 401/403 on all 3 legs (see evidence doc: the
  Stratex status GET is public by design; its control surface 401s).
"""

import json
import sys
import time
import urllib.error
import urllib.request
import uuid

BASES = {
    "stratex": "http://127.0.0.1:8003",
    "futuris": "http://127.0.0.1:8004",
    "intelx": "http://127.0.0.1:8005",
}

ENV_FILES = {
    "stratex": ("/opt/friday_universe/Stratex/.env", "/opt/friday_universe/.env"),
    "futuris": ("/opt/friday_universe/Futuris/.env", "/opt/friday_universe/.env"),
    "intelx": ("/opt/friday_universe/IntelX/.env", "/opt/friday_universe/.env"),
}

KEY_VARS = {
    "stratex": ("BOT_API_KEY",),
    "futuris": ("FUTURIS_FRIDAY_API_KEY", "FUTURIS_API_KEY"),
    "intelx": ("INTELX_FRIDAY_API_KEY", "FRIDAY_API_KEY"),
}


def read_key(leg):
    for path in ENV_FILES[leg]:
        try:
            for line in open(path):
                for var in KEY_VARS[leg]:
                    if line.startswith(var + "="):
                        value = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
                        if value:
                            return value
        except OSError:
            continue
    return None


def call(base, method, path, headers=None, body=None, timeout=400):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers=headers or {})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode(), time.time() - t0
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()[:600], time.time() - t0
    except Exception as err:  # noqa: BLE001 - probe must report, not crash
        return "ERR", str(err)[:300], time.time() - t0


def probe_stratex():
    base = BASES["stratex"]
    code, body, _ = call(base, "GET", "/v1/friday/supervision/status")
    print(f"UNAUTH status: {code}")
    try:
        d = json.loads(body).get("data", {})
        print(f"UNAUTH balance: {d.get('balance')} positions: "
              f"{d.get('position_count')} engine: {d.get('engine')}")
    except Exception:
        print(f"UNAUTH body: {body[:300]}")
    key = read_key("stratex")
    print("KEY configured:", bool(key))
    code, body, _ = call(base, "GET", "/v1/friday/supervision/status",
                         headers={"X-API-Key": key} if key else {})
    print(f"AUTH status: {code}")
    try:
        d = json.loads(body).get("data", {})
        print(f"AUTH balance: {d.get('balance')} positions: "
              f"{d.get('position_count')} ledger: "
              f"{json.dumps(d.get('ledger_scorecard'))[:300]}")
    except Exception:
        print(f"AUTH body: {body[:300]}")
    code, body, _ = call(base, "POST", "/v1/friday/supervision/panic",
                         headers={"Content-Type": "application/json"}, body={})
    print(f"UNAUTH panic POST: {code} {body[:150]}")


def probe_futuris():
    base = BASES["futuris"]
    payload = {
        "friday_request_id": "friday_req_" + uuid.uuid4().hex[:6],
        "target": "service:checkout:capacity_exceedance_24h",
        "horizon": "24h",
        "confidence_level": 0.90,
        "context": {"source": "friday_orchestrator"},
    }
    code, body, dt = call(base, "POST", "/v1/friday/forecast",
                          headers={"Content-Type": "application/json"},
                          body=payload, timeout=300)
    print(f"UNAUTH forecast: {code} in {dt:.1f}s :: {body[:300]}")
    key = read_key("futuris")
    print("KEY configured:", bool(key))
    code, body, dt = call(base, "POST", "/v1/friday/forecast",
                          headers={"Content-Type": "application/json",
                                   "X-API-Key": key} if key else
                          {"Content-Type": "application/json"},
                          body=payload, timeout=300)
    print(f"AUTH forecast: {code} in {dt:.1f}s")
    try:
        j = json.loads(body)
        print("AUTH top keys:", sorted(j.keys()))
        dist = j.get("predictive_distribution") or {}
        print("AUTH predictive_distribution:",
              {k: dist.get(k) for k in ("p10", "p50", "p90")})
        print("AUTH intervals:", len(j.get("intervals") or []),
              "status:", j.get("status"), "model_used:", j.get("model_used"),
              "evidence_class:", j.get("evidence_class"))
    except Exception:
        print(f"AUTH body: {body[:500]}")


def probe_intelx():
    base = BASES["intelx"]
    payload = {"action": "research_live",
               "payload": {"query": "What is the latest progress on "
                                    "solid-state batteries?"}}
    code, body, dt = call(base, "POST", "/v1/task/execute",
                          headers={"Content-Type": "application/json"},
                          body=payload, timeout=400)
    print(f"UNAUTH execute: {code} in {dt:.1f}s :: {body[:300]}")
    key = read_key("intelx")
    print("KEY configured:", bool(key))
    code, body, dt = call(base, "POST", "/v1/task/execute",
                          headers={"Content-Type": "application/json",
                                   "X-API-Key": key} if key else
                          {"Content-Type": "application/json"},
                          body=payload, timeout=400)
    print(f"AUTH execute: {code} in {dt:.1f}s")
    try:
        j = json.loads(body)
        res = j.get("result") or {}
        print("AUTH findings:", len(res.get("findings") or []),
              "sources:", len(res.get("sources") or []))
        print("AUTH synthesis_status:", res.get("synthesis_status"),
              "answer_kind:", res.get("answer_kind"))
        brief = res.get("brief") or res.get("summary") or ""
        print("AUTH brief len:", len(str(brief)),
              "brief head:", str(brief)[:200])
        print("AUTH envelope status:", j.get("status"),
              "run_id:", res.get("run_id"),
              "durable:", res.get("durable_run"))
    except Exception:
        print(f"AUTH body: {body[:600]}")


if __name__ == "__main__":
    leg = sys.argv[1] if len(sys.argv) > 1 else ""
    {"stratex": probe_stratex,
     "futuris": probe_futuris,
     "intelx": probe_intelx}.get(leg, lambda: print(
         "usage: TASK-REL-007-R1-PROBE.py {stratex|futuris|intelx}"))()
