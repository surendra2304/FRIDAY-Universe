#!/usr/bin/env python3
"""TASK-P22-443 probe — Sentinel approval-path live proof run 4 (Muse 2).

Run on Oracle Server 1 (bridge run_shell server=1), from any cwd.
Reads SENTINEL_API_KEY in-process from the service EnvironmentFile
(/opt/friday_universe/Sentinel/.env); the value is never printed.
Approval tokens are held in server-side result files only and never
printed; requests are identified by request_id.

Exactly-once discipline: guard files in /tmp are written BEFORE each
POST; if a guard exists the script aborts without posting. Responses
are captured server-side so a dropped bridge result cannot force a
re-submission. Leg 2 is a request record only — no approve/deny is
ever issued by this script.
"""
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8008"
G1, G2 = "/tmp/m2_p22443_leg1_guard", "/tmp/m2_p22443_leg2_guard"
R1, R2 = "/tmp/m2_p22443_leg1.json", "/tmp/m2_p22443_leg2.json"
EXPECTED_MD5 = {
    "sentinel/gatekeeper/approval_policy.py": "87ca1ed136d83a53f17dec27828fc4ba",
    "sentinel/gatekeeper/approval_dispatcher.py": "92468726310f17dd6a1f12aadf6a5a83",
    "sentinel/apps/api/main.py": "b5d932aea35bf264fff8ae99206d99bd",
    "sentinel/apps/api/middleware.py": "ceffdcf2ddeadc35183842dbbb350c21",
}
LEG1 = {"agent_name": "MUSE_2", "action": "list sentinel pending approval requests",
        "details": {"purpose": "TASK-P22-443 leg 1 proof", "task": "TASK-P22-443"},
        "risk_level": "LOW", "timeout_sec": 300}
LEG2 = {"agent_name": "MUSE_2", "action": "change sentinel approval policy threshold in production",
        "details": {"purpose": "TASK-P22-443 leg 2 proof, prompt only", "task": "TASK-P22-443"},
        "risk_level": "HIGH", "timeout_sec": 300}


def load_key():
    for line in open("/opt/friday_universe/Sentinel/.env"):
        if line.startswith("SENTINEL_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("SENTINEL_API_KEY not found")


KEY = load_key()
assert len(KEY) >= 32


def req(method, path, payload=None):
    r = urllib.request.Request(BASE + path, method=method)
    r.add_header("X-API-Key", KEY)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, data=data, timeout=60) as resp:
            body = resp.read().decode()
            try:
                return resp.status, json.loads(body)
            except Exception:
                return resp.status, body[:800]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:800]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def preflight():
    print("TIME_UTC", now())
    svc = subprocess.run(["systemctl", "show", "Sentinel.service", "-p", "ActiveState",
                          "-p", "MainPID", "-p", "NRestarts", "-p", "ExecMainStartTimestamp"],
                         capture_output=True, text=True).stdout.replace("\n", " ")
    print("SVC", svc)
    s, h = req("GET", "/health")
    print("HEALTH", s, {k: h.get(k) for k in ("audit_chain_valid", "audit_chain_entries", "kill_switch_active")})
    s, r = req("GET", "/ready")
    print("READY", s, r.get("checks", {}).get("telegram_channel"), r.get("modules_active"))
    s, p = req("GET", "/api/v1/approvals/pending")
    print("PENDING", s, len(p) if isinstance(p, list) else p)
    for rel, exp in EXPECTED_MD5.items():
        m = hashlib.md5(open("/opt/friday_universe/Sentinel/" + rel, "rb").read()).hexdigest()
        print("MD5", rel, m, "MATCH" if m == exp else "DIFF")
    sys.path.insert(0, "/opt/friday_universe/Sentinel")
    from sentinel.gatekeeper.approval_policy import classify_approval
    for name, leg, risk in [("leg1 LOW", LEG1, "LOW"), ("leg1 HIGH", LEG1, "HIGH"),
                            ("leg2 HIGH", LEG2, "HIGH"), ("leg2 LOW", LEG2, "LOW")]:
        c = classify_approval(agent_name="MUSE_2", action=leg["action"], risk_level=risk, details=leg["details"])
        print("CLASSIFY", name, c.tier, c.category, c.hard_bound)
    return h, p


def legs():
    if os.path.exists(G1) or os.path.exists(G2):
        raise SystemExit("ABORT guard exists — legs already fired")
    s, h = req("GET", "/health")
    s, p = req("GET", "/api/v1/approvals/pending")
    if h.get("kill_switch_active") is not False or not (isinstance(p, list) and len(p) == 0):
        raise SystemExit("ABORT precondition (kill switch / pending)")
    open(G1, "w").write(now())
    s1, r1 = req("POST", "/api/v1/approvals/request", LEG1)
    json.dump({"http": s1, "response": r1}, open(R1, "w"))
    print("LEG1", s1, {k: r1.get(k) for k in ("request_id", "status", "policy_tier", "policy_category", "decided_at")})
    s, p = req("GET", "/api/v1/approvals/pending")
    if not (isinstance(p, list) and len(p) == 0):
        raise SystemExit("ABORT leg2 pending not zero")
    open(G2, "w").write(now())
    s2, r2 = req("POST", "/api/v1/approvals/request", LEG2)
    json.dump({"http": s2, "response": r2}, open(R2, "w"))
    print("LEG2", s2, {k: r2.get(k) for k in ("request_id", "status", "policy_tier", "policy_category", "decided_at", "expires_at")})
    s, p = req("GET", "/api/v1/approvals/pending")
    print("PENDING_AFTER_LEG2", s, len(p) if isinstance(p, list) else p)


def post_expiry():
    r1 = json.load(open(R1))["response"]
    r2 = json.load(open(R2))["response"]
    exp2 = datetime.datetime.fromisoformat(r2["expires_at"])
    wait = (exp2 - datetime.datetime.now(datetime.timezone.utc)).total_seconds() + 12
    if wait > 0:
        time.sleep(min(wait, 420))
    for name, r in [("LEG1", r1), ("LEG2", r2)]:
        s, st = req("GET", f"/api/v1/approvals/{r['token']}/status")
        print(f"STATUS {name}", s, {k: st.get(k) for k in ("request_id", "status", "decided_at")} if isinstance(st, dict) else str(st)[:200])
        s2, page = req("GET", f"/api/v1/approvals/{r['token']}/approve")
        body = page if isinstance(page, str) else json.dumps(page)
        print(f"APPROVE_PAGE {name}", s2, "Approval no longer pending" in body)
    s, p = req("GET", "/api/v1/approvals/pending")
    print("PENDING_FINAL", s, len(p) if isinstance(p, list) else p)
    lines = [l for l in open("/opt/friday_universe/Sentinel/logs/audit.jsonl") if l.strip()]
    for name, r in [("LEG1", r1), ("LEG2", r2)]:
        hits = [l for l in lines if r["request_id"] in l]
        print(f"LEDGER_LINES {name}", r["request_id"], len(hits))
    j = subprocess.run(["journalctl", "-u", "Sentinel.service", "--since", "2026-12-04 11:40:00", "--no-pager"],
                       capture_output=True, text=True, timeout=120).stdout
    print("JOURNAL_QUEUED", j.count("[SENTINEL APPROVAL QUEUED]"), "TG_ERROR", j.count("Telegram notification dispatch error"))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preflight"
    {"preflight": preflight, "legs": legs, "post_expiry": post_expiry}[mode]()
