import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8008"
OUT = "/tmp/p22141r_legs.json"
TOK = "/tmp/p22141r_token.txt"
LEG1 = "measure sentinel approval pending count"
LEG2 = "restart sentinel approval policy engine in production"

def now_ist():
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S IST")

def read_key():
    key = None
    with open("/opt/friday_universe/Sentinel/.env") as f:
        for line in f:
            line = line.strip()
            if line.startswith("SENTINEL_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key

def call(method, path, key=None, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if key:
        req.add_header("X-API-Key", key)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode(errors="replace")
            return r.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(raw) if raw else {}
        except Exception:
            return e.code, {"raw": raw[:300]}

def pending_items(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("items", payload.get("pending", []))
    return []

def save(out):
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)

def main():
    out = {"task": "TASK-P22-141", "phase": "legs", "legs_start_ist": now_ist()}
    if os.path.exists(OUT) or os.path.exists(TOK):
        print("ABORT: guard file already exists; refusing to re-fire.", flush=True)
        print(json.dumps({"out_exists": os.path.exists(OUT), "token_exists": os.path.exists(TOK)}, indent=2), flush=True)
        sys.exit(2)
    key = read_key()
    out["key_len"] = len(key) if key else 0
    st, health = call("GET", "/health", timeout=30)
    out["guard_health_http"] = st
    out["guard_health"] = {k: health.get(k) for k in ["status", "audit_chain_valid", "audit_chain_entries", "kill_switch_active"] if k in health}
    st, pending = call("GET", "/api/v1/approvals/pending", key, timeout=25)
    items = pending_items(pending)
    out["guard_pending_http"] = st
    out["guard_pending_count"] = len(items)
    if st != 200 or health.get("kill_switch_active") or len(items) != 0:
        print(json.dumps(out, indent=2), flush=True)
        print("ABORT: guard failed; nothing fired.", flush=True)
        sys.exit(3)

    t1 = now_ist()
    st1, r1 = call("POST", "/api/v1/approvals/request", key,
                   {"agent_name": "MUSE_7", "action": LEG1, "risk_level": "LOW",
                    "details": {"purpose": "TASK-P22-141 re-proof leg 1", "task": "TASK-P22-141"}}, timeout=40)
    out["leg1"] = {"action": LEG1, "submitted_ist": t1, "http": st1,
                   "request_id": r1.get("request_id"), "status": r1.get("status"),
                   "policy_tier": r1.get("policy_tier"), "policy_category": r1.get("policy_category"),
                   "created_at": r1.get("created_at"), "decided_at": r1.get("decided_at"),
                   "decision_reason": r1.get("decision_reason")}
    save(out)
    print("leg1_saved", json.dumps(out["leg1"]), flush=True)

    t2 = now_ist()
    st2, r2 = call("POST", "/api/v1/approvals/request", key,
                   {"agent_name": "MUSE_7", "action": LEG2, "risk_level": "HIGH",
                    "details": {"purpose": "TASK-P22-141 re-proof leg 2, prompt only", "task": "TASK-P22-141"}}, timeout=40)
    tok2 = r2.get("token")
    out["leg2"] = {"action": LEG2, "submitted_ist": t2, "http": st2,
                   "request_id": r2.get("request_id"), "status": r2.get("status"),
                   "policy_tier": r2.get("policy_tier"), "policy_category": r2.get("policy_category"),
                   "created_at": r2.get("created_at"), "expires_at": r2.get("expires_at"),
                   "decided_at": r2.get("decided_at"), "decision_reason": r2.get("decision_reason"),
                   "token_held_on_server": bool(tok2), "token_len": len(tok2) if tok2 else 0}
    if tok2:
        with open(TOK, "w") as f:
            f.write(tok2)
        os.chmod(TOK, 0o600)
    save(out)
    print("leg2_saved", json.dumps(out["leg2"]), flush=True)

    st3, pending3 = call("GET", "/api/v1/approvals/pending", key, timeout=25)
    items3 = pending_items(pending3)
    out["after_pending_http"] = st3
    out["after_pending_count"] = len(items3)
    out["after_pending"] = [{"request_id": it.get("request_id"), "status": it.get("status"), "policy_tier": it.get("policy_tier"), "policy_category": it.get("policy_category")} for it in items3 if isinstance(it, dict)]
    out["legs_end_ist"] = now_ist()
    save(out)
    print(json.dumps(out, indent=2), flush=True)
    print("legs_output_saved:", OUT, flush=True)
    print("token_saved_on_server:", bool(tok2), flush=True)

if __name__ == "__main__":
    main()
