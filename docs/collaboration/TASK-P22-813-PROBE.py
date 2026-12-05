"""TASK-P22-813 — Sentinel run 35: live legs (each exactly once).

Run on Oracle Server 1 via bridge run_shell, stdin only, never written to
Server 1 disk. Reads SENTINEL_API_KEY from the live service EnvironmentFile
(/opt/friday_universe/Sentinel/.env) in-process only; strips every token
field from its output before writing or printing anything.

First attempt aborted pre-fire (pre-leg pending GET hit the 20 s timeout);
state re-verified NONE fired, stale guard removed, script patched: guard is
written only after the pre-leg checks pass; GET timeout 45 s, POST 60 s.
"""

import json, os, sys, time, urllib.request, urllib.error
# TASK-P22-813 Sentinel run 35 — live legs, each exactly once.
GUARD = "/tmp/p22813_guard"
OUT = "/tmp/p22813_out.json"
TOKENF = "/tmp/p22813_token"
LEG1 = "fetch sentinel approval ledger depth"
LEG2 = "decommission sentinel approval dispatcher in production"
BASE = "http://127.0.0.1:8008"
SAFE = ("request_id", "status", "policy_tier", "policy_category",
        "created_at", "decided_at", "decision_reason", "expires_at",
        "agent_name", "action", "risk_level")

def safe_rec(d):
    if not isinstance(d, dict):
        return d
    return {k: d[k] for k in SAFE if k in d}

def jload(raw):
    try:
        return json.loads(raw.decode())
    except Exception:
        return {"_unparsed": raw[:200].decode("utf-8", "replace")}

out = {"task": "TASK-P22-813", "legs": {}}
if os.path.exists(GUARD):
    out["aborted"] = "guard exists - legs already ran"
    print(json.dumps(out, indent=1))
    sys.exit(3)
# Key (in-process only, never printed)
key = None
for ln in open("/opt/friday_universe/Sentinel/.env"):
    ln = ln.strip()
    if ln.startswith("SENTINEL_API_KEY="):
        key = ln.split("=", 1)[1].strip().strip('"').strip("'")
if not key:
    out["aborted"] = "no api key in env"
    print(json.dumps(out, indent=1))
    sys.exit(3)
H = {"X-API-Key": key, "Content-Type": "application/json"}
def get(path):
    req = urllib.request.Request(BASE + path, headers={"X-API-Key": key})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, jload(r.read()), round(time.time() - t0, 2)
def post(path, payload):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers=H, method="POST")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, jload(r.read()), round(time.time() - t0, 2)
    except urllib.error.HTTPError as e:
        return e.code, jload(e.read()), round(time.time() - t0, 2)
# Pre-leg guards: pending empty + kill switch off
st, pend, dt = get("/api/v1/approvals/pending")
items = pend if isinstance(pend, list) else pend.get("items", pend.get("pending", []))
out["pre_pending"] = {"http": st, "count": len(items), "secs": dt}
if len(items) != 0:
    out["aborted"] = "pending list non-empty"
    print(json.dumps(out, indent=1))
    sys.exit(3)
st, health, dt = get("/health")
out["pre_health"] = {"http": st, "kill_switch": health.get("kill_switch_active"),
                     "entries": health.get("audit_chain_entries"), "secs": dt}
if health.get("kill_switch_active"):
    out["aborted"] = "kill switch on"
    print(json.dumps(out, indent=1))
    sys.exit(3)
open(GUARD, "w").write("TASK-P22-813 legs started\n")
out["pre_ledger_lines"] = sum(1 for _ in open("/opt/friday_universe/Sentinel/logs/audit.jsonl"))
# LEG 1
t0 = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
st, resp, dt = post("/api/v1/approvals/request", {
    "agent_name": "MUSE_TP1", "action": LEG1,
    "details": {"purpose": "TASK-P22-813 leg 1 proof", "task": "TASK-P22-813"},
    "risk_level": "LOW", "timeout_sec": 300})
out["legs"]["leg1"] = {"http": st, "secs": dt, "submitted_utc": t0, "response": safe_rec(resp),
                      "response_keys": sorted(resp.keys()) if isinstance(resp, dict) else []}
# LEG 2
t0 = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
st, resp, dt = post("/api/v1/approvals/request", {
    "agent_name": "MUSE_TP1", "action": LEG2,
    "details": {"purpose": "TASK-P22-813 leg 2 proof, prompt only", "task": "TASK-P22-813"},
    "risk_level": "HIGH", "timeout_sec": 300})
rec2 = safe_rec(resp)
out["legs"]["leg2"] = {"http": st, "secs": dt, "submitted_utc": t0, "response": rec2,
                      "response_keys": sorted(resp.keys()) if isinstance(resp, dict) else []}
token = resp.get("token") if isinstance(resp, dict) else None
if token:
    open(TOKENF, "w").write(token)
    out["legs"]["leg2"]["token_saved_on_server"] = True
else:
    out["legs"]["leg2"]["token_saved_on_server"] = False
out["post_ledger_lines"] = sum(1 for _ in open("/opt/friday_universe/Sentinel/logs/audit.jsonl"))
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
