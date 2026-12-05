"""TASK-P22-813 — Sentinel run 35: post-expiry check (run-33 standard).

Run on Oracle Server 1 via bridge run_shell after leg-2 expiry, stdin only.
Reads the leg-2 token from /tmp/p22813_token IN-PROCESS ONLY for the
status-by-token read; never prints it. Verifies status by token, pending
list, persisted queue record, /health, ledger chain-link, service state,
then deletes the guard/output/token files.

NOTE: the persisted-store read in this script parses the store as a flat
list and returns 0 records — the store is {version, pending: [...]}.
The corrected re-read (persisted2.py, kept in the local run folder) found
both records; see the evidence doc.
"""

import json, os, subprocess, time, urllib.request, urllib.error
# TASK-P22-813 Sentinel run 35 — post-expiry check (run-33 standard).
# Reads leg-2 token from /tmp/p22813_token IN-PROCESS ONLY; never prints it.
LEG1_ID = "appr_3bf055ea7b22"
LEG2_ID = "appr_93b2db41f484"
BASE = "http://127.0.0.1:8008"
SAFE = ("request_id", "status", "policy_tier", "policy_category",
        "created_at", "decided_at", "decision_reason", "expires_at",
        "agent_name", "action", "risk_level")
out = {"task": "TASK-P22-813", "phase": "post-expiry"}
token = open("/tmp/p22813_token").read().strip()
key = None
for ln in open("/opt/friday_universe/Sentinel/.env"):
    ln = ln.strip()
    if ln.startswith("SENTINEL_API_KEY="):
        key = ln.split("=", 1)[1].strip().strip('"').strip("'")
H = {"X-API-Key": key}
def get(path):
    req = urllib.request.Request(BASE + path, headers=H)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, json.loads(r.read().decode()), round(time.time() - t0, 2)
    except urllib.error.HTTPError as e:
        return e.code, {"_error": e.read().decode("utf-8", "replace")[:200]}, round(time.time() - t0, 2)
def safe_rec(d):
    return {k: d[k] for k in SAFE if isinstance(d, dict) and k in d}
# 1. Status by token (before any cleanup)
st, resp, dt = get("/api/v1/approvals/" + token + "/status")
out["leg2_status_by_token"] = {"http": st, "secs": dt, "record": safe_rec(resp)}
# 2. Pending list
st, pend, dt = get("/api/v1/approvals/pending")
items = pend if isinstance(pend, list) else pend.get("items", pend.get("pending", []))
out["pending"] = {"http": st, "count": len(items), "secs": dt}
# 3. Persisted queue record (non-token fields only)
store = json.load(open("/var/lib/friday-universe/pending_approvals.json"))
recs = store if isinstance(store, list) else store.get("records", store.get("approvals", []))
out["persisted_total"] = len(recs)
for rid, tag in [(LEG1_ID, "leg1"), (LEG2_ID, "leg2")]:
    hit = [r for r in recs if isinstance(r, dict) and r.get("request_id") == rid]
    if hit:
        r = hit[0]
        out["persisted_" + tag] = {"found": True, "count": len(hit),
            "status": r.get("status"), "decided_at": r.get("decided_at"),
            "decision_reason": r.get("decision_reason"),
            "created_at": r.get("created_at"), "expires_at": r.get("expires_at")}
    else:
        out["persisted_" + tag] = {"found": False}
# 4. Health
st, health, dt = get("/health")
out["health"] = {"http": st, "entries": health.get("audit_chain_entries"),
                 "chain_valid": health.get("audit_chain_valid"),
                 "kill_switch": health.get("kill_switch_active"), "secs": dt}
# 5. Ledger
led = "/opt/friday_universe/Sentinel/logs/audit.jsonl"
lines = open(led).read().splitlines()
out["ledger_lines"] = len(lines)
out["leg1_id_lines"] = sum(1 for l in lines if LEG1_ID in l)
out["leg2_id_lines"] = sum(1 for l in lines if LEG2_ID in l)
ent = [json.loads(l) for l in lines]
l1 = [e for e in ent if LEG1_ID in json.dumps(e)]
if l1:
    e = l1[0]
    out["leg1_ledger"] = {"seq": e.get("seq"), "entry_id": e.get("entry_id"),
        "event_type": e.get("event_type"), "actor": e.get("actor"),
        "target": e.get("target"), "action_type": e.get("action_type"),
        "decision": e.get("decision"), "timestamp": e.get("timestamp"),
        "previous_hash": e.get("previous_hash"), "current_hash": e.get("current_hash")}
    prev = [x for x in ent if x.get("seq") == e.get("seq") - 1]
    out["chain_link_prev_to_leg1"] = (prev[0].get("current_hash") == e.get("previous_hash")) if prev else None
    out["prev_seq_entry_type"] = prev[0].get("event_type") if prev else None
appr = [e for e in ent if "APPROVAL" in (e.get("event_type") or "")]
out["last_approval_seq"] = appr[-1].get("seq") if appr else None
out["approval_events_after_472"] = [e.get("seq") for e in appr if e.get("seq", 0) > 472]
# 6. Service unchanged
s = subprocess.run(["systemctl", "show", "Sentinel.service", "-p",
                    "ActiveState,MainPID,NRestarts,ActiveEnterTimestamp"],
                   capture_output=True, text=True)
out["service"] = s.stdout.strip().replace("\n", " | ")
# 7. Cleanup
for f in ["/tmp/p22813_guard", "/tmp/p22813_out.json", "/tmp/p22813_token"]:
    try:
        os.remove(f)
    except FileNotFoundError:
        pass
left = [f for f in ["/tmp/p22813_guard", "/tmp/p22813_out.json", "/tmp/p22813_token"]
        if os.path.exists(f)]
out["cleanup_remaining"] = left
print(json.dumps(out, indent=1))
