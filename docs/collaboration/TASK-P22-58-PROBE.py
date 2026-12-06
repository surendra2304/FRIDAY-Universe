#!/usr/bin/env python3
"""TASK-P22-58 — Sentinel approval-path live proof run 11 (legs).

Leg 1: one low-risk action auto-approved (exactly once).
Leg 2: one high-risk action prompting on Telegram (exactly once).
Runs on Oracle Server 1 against the live Sentinel (127.0.0.1:8008).

Safety:
- The API key is read from the service EnvironmentFile in-process only and
  is NEVER printed. The leg-2 token is saved to /tmp/p2258_token (server
  side only, for the post-expiry check) and NEVER printed.
- Guard file /tmp/p2258_legs.json is written after EACH leg. If it already
  records a leg, that leg is NOT re-submitted; the recorded result is reused.
- A POST that times out client-side is NOT blindly retried: the script first
  checks the ledger (leg 1) / pending list (leg 2) to see whether it landed.
- The approval request is a record only: nothing executes an action because
  its approval record exists (no executor on this path).
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8008"
ENV_FILE = "/opt/friday_universe/Sentinel/.env"
LEDGER = "/opt/friday_universe/Sentinel/logs/audit.jsonl"
GUARD_FILE = "/tmp/p2258_legs.json"
TOKEN_FILE = "/tmp/p2258_token"
TASK = "TASK-P22-58"
AGENT = "MUSE_15"
STARTED_AT = time.time()
STARTED_ISO = datetime.now(timezone.utc).isoformat()

LEG1 = {"agent_name": AGENT, "action": "list sentinel pending approval requests",
        "details": {"purpose": "TASK-P22-58 leg 1 proof", "task": TASK},
        "risk_level": "LOW"}
LEG2 = {"agent_name": AGENT, "action": "change sentinel approval policy threshold in production",
        "details": {"purpose": "TASK-P22-58 leg 2 proof, prompt only", "task": TASK},
        "risk_level": "HIGH"}


def log(msg):
    print("[%s] %s" % (datetime.now(timezone.utc).isoformat(), msg), flush=True)


def load_key():
    for line in open(ENV_FILE):
        line = line.strip()
        if line.startswith("SENTINEL_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("SENTINEL_API_KEY not found in EnvironmentFile")


def http(method, path, key, payload=None, attempts=3):
    """GETs retry transient socket timeouts (safe). POSTs use attempts=1:
    a POST timeout goes through post_approval() recovery, never blind retry."""
    last = None
    for attempt in range(attempts):
        try:
            data = json.dumps(payload).encode() if payload is not None else None
            headers = {"X-API-Key": key}
            if data is not None:
                headers["Content-Type"] = "application/json"
            req = urllib.request.Request(BASE + path, data=data, headers=headers,
                                         method=method)
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read() or b"null"
                return resp.status, json.loads(body)
        except (TimeoutError, OSError, urllib.error.URLError) as e:
            last = e
            log("http %s %s attempt %d failed: %s" % (method, path, attempt + 1, e))
            time.sleep(2)
    raise last


def grep_count(pattern, path=LEDGER):
    r = subprocess.run(["grep", "-c", pattern, path],
                       capture_output=True, text=True)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return 0


def journal_error_count():
    since = datetime.fromtimestamp(STARTED_AT, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    r = subprocess.run(["journalctl", "-u", "Sentinel.service", "--since", since,
                        "--no-pager"], capture_output=True, text=True)
    n = 0
    for line in r.stdout.splitlines():
        if ("Telegram notification dispatch error" in line
                or "[SENTINEL APPROVAL QUEUED]" in line):
            n += 1
    return n


def health_entries(key):
    _, h = http("GET", "/health", key)
    return h.get("audit_chain_entries"), h.get("audit_chain_valid")


def ledger_auto_entry(action):
    """Find this run's leg-1 auto-approve ledger entry, if it landed."""
    try:
        lines = open(LEDGER).read().splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        d = e.get("details") or {}
        if (e.get("event_type") == "APPROVAL_AUTO_APPROVED"
                and d.get("agent_name") == AGENT
                and d.get("action") == action
                and (e.get("timestamp") or "") >= STARTED_ISO[:19]):
            return e
    return None


def post_approval(key, payload, leg_name):
    """POST once; on client-side timeout, verify whether it landed before
    any re-POST. Returns the pending-record dict (token stripped)."""
    try:
        status, rec = http("POST", "/api/v1/approvals/request", key, payload,
                           attempts=1)
        log("%s POST -> HTTP %d" % (leg_name, status))
        return rec
    except (TimeoutError, OSError, urllib.error.URLError) as e:
        log("%s POST timed out client-side (%s); checking whether it landed" % (leg_name, e))
        if leg_name == "leg1":
            entry = ledger_auto_entry(payload["action"])
            if entry:
                log("leg1 landed (ledger seq %s); reusing its request_id" % entry.get("seq"))
                return {"request_id": (entry.get("details") or {}).get("request_id"),
                        "status": "APPROVED", "policy_tier": "AUTO_APPROVE",
                        "policy_category": "read_only",
                        "decision_reason": (entry.get("details") or {}).get("policy_reason"),
                        "recovered_from_ledger": True,
                        "ledger_seq": entry.get("seq")}
        else:
            _, pending = http("GET", "/api/v1/approvals/pending", key)
            hits = [p for p in pending
                    if p.get("agent_name") == AGENT
                    and p.get("action") == payload["action"]]
            if len(hits) == 1:
                log("leg2 landed (pending list has exactly this request); reusing it")
                rec = dict(hits[0])
                rec["recovered_from_pending"] = True
                return rec
        log("%s did NOT land; re-POSTing once" % leg_name)
        status, rec = http("POST", "/api/v1/approvals/request", key, payload,
                           attempts=1)
        log("%s re-POST -> HTTP %d" % (leg_name, status))
        return rec


def save_guard(state):
    with open(GUARD_FILE, "w") as f:
        json.dump(state, f, indent=2)


def main():
    key = load_key()
    state = {}
    try:
        state = json.load(open(GUARD_FILE))
        log("guard file exists; recorded legs: %s" % sorted(state.get("legs", {})))
    except (OSError, ValueError):
        state = {"task": TASK, "started_utc": STARTED_ISO, "legs": {}}
    legs = state.setdefault("legs", {})

    # ---- LEG 1: low-risk auto-approve, exactly once ----
    if "leg1" in legs:
        leg1 = legs["leg1"]
        log("leg1 already recorded (request %s); NOT re-submitting"
            % leg1.get("request_id"))
    else:
        leg1 = post_approval(key, LEG1, "leg1")
        token = leg1.pop("token", None)  # never printed, never saved here
        leg1["submitted_utc"] = datetime.now(timezone.utc).isoformat()
        leg1["ledger_grep_count"] = grep_count(leg1["request_id"])
        entries, valid = health_entries(key)
        leg1["health_entries_after"] = entries
        leg1["health_chain_valid"] = valid
        legs["leg1"] = leg1
        save_guard(state)
        log("leg1 recorded: %s %s/%s ledger_grep=%d entries=%d"
            % (leg1.get("request_id"), leg1.get("policy_tier"),
               leg1.get("policy_category"), leg1["ledger_grep_count"], entries))

    # ---- LEG 2: high-risk Telegram prompt, exactly once ----
    if "leg2" in legs:
        leg2 = legs["leg2"]
        log("leg2 already recorded (request %s); NOT re-submitting"
            % leg2.get("request_id"))
    else:
        leg2 = post_approval(key, LEG2, "leg2")
        token = leg2.pop("token", None)
        if token:
            with open(TOKEN_FILE, "w") as f:
                f.write(token)
            log("leg2 token saved server-side to %s (not printed)" % TOKEN_FILE)
        leg2["submitted_utc"] = datetime.now(timezone.utc).isoformat()
        _, pending = http("GET", "/api/v1/approvals/pending", key)
        leg2["pending_count_after"] = len(pending)
        leg2["pending_has_this_request"] = any(
            p.get("request_id") == leg2.get("request_id") for p in pending)
        leg2["ledger_grep_count"] = grep_count(leg2["request_id"])
        entries, valid = health_entries(key)
        leg2["health_entries_after"] = entries
        leg2["health_chain_valid"] = valid
        leg2["journal_error_lines_since_start"] = journal_error_count()
        legs["leg2"] = leg2
        save_guard(state)
        log("leg2 recorded: %s %s/%s pending=%d ledger_grep=%d entries=%d journal_errors=%d"
            % (leg2.get("request_id"), leg2.get("policy_tier"),
               leg2.get("policy_category"), leg2["pending_count_after"],
               leg2["ledger_grep_count"], entries,
               leg2["journal_error_lines_since_start"]))

    summary = {"task": TASK, "run": 11, "agent": AGENT,
               "started_utc": STARTED_ISO,
               "leg1": legs["leg1"], "leg2": legs["leg2"]}
    print("SUMMARY " + json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())

