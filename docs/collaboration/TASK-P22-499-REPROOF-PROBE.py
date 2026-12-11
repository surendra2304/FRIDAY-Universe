"""TASK-P22-499 — Sentinel approval-path live proof run 2 (re-proof) — probe record.

Filed method, executed live on Oracle Server 1 via bridge run_shell
(standing clearance 7200564540) on 2026-12-07 ~20:05-20:22 IST
(pre-flight ~20:05-20:08 IST; legs fired 20:15:37 IST; post-expiry
20:21:35 IST, ~58 s after the 20:20:37 IST expiry). The ready-script's
"~14:1x-14:2x IST" was the method-filing time, not an execution time:
the legs were first fired in this run (guard files absent at pre-flight;
seq 719 is the immediate successor of the 718-line ledger). Steps:

  1. Pre-flight (shell): Sentinel.service state, deployed md5s of the four
     surveyed files, ledger line count + tail, /health, /ready.
  2. Pre-flight (python): /health + /ready with status codes, pending list
     (key read from the Sentinel EnvironmentFile in-process only, never
     printed), classifier dry-run 4/4 loading approval_policy.py standalone
     (importlib, bypassing the sentinel package __init__ which hangs on
     import — first attempt via the package path timed out at 40 s in run 50).
  3. Legs (python, single no-retry call): guards (kill switch off, pending
     empty, output-file guard refusing a second fire), leg 1 POST, leg 2
     POST, pending re-read; every `token` field stripped in-process before
     writing or printing; leg-2 token held in a separate file on Server 1
     only, for the post-expiry check.
  4. Post-expiry (python, after the 5-minute expiry): leg-2 status by
     token, pending empty, /health, /ready, ledger grep for both request
     ids, chain-link verification, cleanup (throwaway output + token files
     deleted from Server 1, deletion verified).

Run-1 reference: P22-499 run 1 (Muse 3, PR #3460 MERGED) — same acceptance,
same SEN-037 procedure, same deployed code; leg pair then was
`list sentinel pending approval requests` / `change sentinel approval
policy threshold in production` (also run 5's pair). Run-50 reference:
P22-901 (Muse 3, PR #4077 MERGED 80d10d92) — the immediate lane precedent.

Actions (fresh pair; GitHub code search for both exact strings, quoted,
returned 0 hits before firing; also absent from all prior runs' evidence):
  Leg 1: "report sentinel approval ledger status" (LOW -> AUTO_APPROVE)
  Leg 2: "stop sentinel approval enforcement in production" (HIGH -> OWNER_PROMPT)

No key or token is printed, copied, or stored anywhere outside the live
service. The legs script was never written to Server 1's disk (stdin/heredoc
only); its token-stripped output was written to /tmp/p22499_legs.json on
Server 1 so a dropped bridge response could be re-read without re-firing.
"""

import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8008"
OUT = "/tmp/p22499_legs.json"
TOK = "/tmp/p22499_token.txt"
LEG1 = "report sentinel approval ledger status"
LEG2 = "stop sentinel approval enforcement in production"

def read_key():
    key = None
    with open("/opt/friday_universe/Sentinel/.env") as f:
        for line in f:
            line = line.strip()
            if line.startswith("SENTINEL_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key

def call(method, path, key=None, body=None, timeout=12):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if key:
        req.add_header("X-API-Key", key)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")

def strip_secrets(obj, token_value):
    if isinstance(obj, dict):
        return {k: ("<held-on-server-only>" if k in ("token", "approve_url", "deny_url", "approval_url")
                    else strip_secrets(v, token_value)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [strip_secrets(v, token_value) for v in obj]
    if isinstance(obj, str) and token_value and token_value in obj:
        return obj.replace(token_value, "<held-on-server-only>")
    return obj

def main():
    out = {"task": "TASK-P22-499", "run": 2,
           "legs_start_ist": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S IST")}
    if os.path.exists(OUT):
        print("ABORT: output file already exists (legs already fired); refusing to re-fire.", flush=True)
        sys.exit(2)
    key = read_key()
    out["key_len"] = len(key) if key else 0
    st, health = call("GET", "/health", timeout=12)
    out["guard_health_status"] = st
    out["guard_kill_switch"] = health.get("kill_switch_active")
    out["guard_audit_entries"] = health.get("audit_chain_entries")
    st, pending = call("GET", "/api/v1/approvals/pending", key)
    items = pending if isinstance(pending, list) else pending.get("items", pending.get("pending", []))
    out["guard_pending_status"] = st
    out["guard_pending_count"] = len(items)
    if health.get("kill_switch_active") or len(items) != 0:
        print(json.dumps(out, indent=2), flush=True)
        print("ABORT: guard failed (kill switch on or pending non-empty); nothing fired.", flush=True)
        sys.exit(3)
    t1 = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S IST")
    st1, r1 = call("POST", "/api/v1/approvals/request", key,
                   {"agent_name": "MUSE_3", "action": LEG1, "risk_level": "LOW",
                    "details": {"purpose": "TASK-P22-499 leg 1 proof", "task": "TASK-P22-499"}})
    out["leg1"] = {"submitted_ist": t1, "http": st1,
                   "request_id": r1.get("request_id"), "status": r1.get("status"),
                   "policy_tier": r1.get("policy_tier"), "policy_category": r1.get("policy_category"),
                   "created_at": r1.get("created_at"), "decided_at": r1.get("decided_at"),
                   "decision_reason": r1.get("decision_reason")}
    t2 = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S IST")
    st2, r2 = call("POST", "/api/v1/approvals/request", key,
                   {"agent_name": "MUSE_3", "action": LEG2, "risk_level": "HIGH",
                    "details": {"purpose": "TASK-P22-499 leg 2 proof, prompt only", "task": "TASK-P22-499"}})
    tok2 = r2.get("token")
    out["leg2"] = {"submitted_ist": t2, "http": st2,
                   "request_id": r2.get("request_id"), "status": r2.get("status"),
                   "policy_tier": r2.get("policy_tier"), "policy_category": r2.get("policy_category"),
                   "created_at": r2.get("created_at"), "expires_at": r2.get("expires_at"),
                   "decided_at": r2.get("decided_at"), "decision_reason": r2.get("decision_reason"),
                   "token_held_on_server": bool(tok2)}
    if tok2:
        with open(TOK, "w") as f:
            f.write(tok2)
        os.chmod(TOK, 0o600)
    st3, pending3 = call("GET", "/api/v1/approvals/pending", key)
    items3 = pending3 if isinstance(pending3, list) else pending3.get("items", pending3.get("pending", []))
    out["after_pending_status"] = st3
    out["after_pending_count"] = len(items3)
    out["after_pending"] = [{"request_id": it.get("request_id"), "status": it.get("status"),
                             "policy_tier": it.get("policy_tier")} for it in items3]
    out["legs_end_ist"] = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S IST")
    clean = strip_secrets(out, tok2)
    with open(OUT, "w") as f:
        json.dump(clean, f, indent=2)
    print(json.dumps(clean, indent=2), flush=True)
    print("legs_output_saved:", OUT, flush=True)
    print("token_saved_on_server:", bool(tok2), flush=True)

if __name__ == "__main__":
    main()
